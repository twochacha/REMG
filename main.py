import sys
import numpy as np
import pandas as pd
import pyqtgraph as pg
from PyQt5.QtWidgets import QApplication
import threading
from collections import deque
import time
from PyQt5.QtWidgets import QApplication, QDialog
from config import BAUD_RATE, PACKET_SIZE, WINDOW_SIZE, ENABLE_MTG
from gui import PortSelectionDialog
from calibration import safe_inverse_mt
from reader import read_thread
from processor import process_thread

np.seterr(all='ignore')
data_queue = deque()
queue_lock = threading.Lock()
raw_bytes_buffer = bytearray()
raw_lock = threading.Lock()
lock = threading.Lock()
save_buffer = []
write_index = 0

if __name__ == '__main__':
    app = QApplication(sys.argv)
    dialog = PortSelectionDialog()
    if dialog.exec_() != QDialog.Accepted:
        sys.exit(0)
    SERIAL_PORT = dialog.get_selected_port()
    channel_counts = dialog.get_channel_count()

    display_channels = []
    for modality, count in channel_counts.items():
        if modality == "МТГ" and not ENABLE_MTG:
            continue
        for i in range(1, count + 1):
            display_channels.append(f"{modality} {i}")
    channel_buffers = {name: np.zeros(WINDOW_SIZE) for name in display_channels}

    # Потоки
    t_read = threading.Thread(target=read_thread, args=(SERIAL_PORT, BAUD_RATE, PACKET_SIZE, data_queue, queue_lock, raw_bytes_buffer, raw_lock), daemon=True)
    t_process = threading.Thread(target=process_thread, args=(PACKET_SIZE, data_queue, queue_lock, raw_bytes_buffer, raw_lock, lock, channel_buffers, save_buffer, write_index, display_channels, WINDOW_SIZE), daemon=True)
    t_read.start()
    t_process.start()

    win = pg.GraphicsLayoutWidget(show=True, title="REMG_8ch")
    win.resize(1000, 1980)
    plots = {}
    curves = {}

    for i, ch in enumerate(display_channels):
        col = i // 8
        row = i % 8
        p = win.addPlot(row=row, col=col, title=ch)
        if ch.startswith("ЭМГ"):
            p.setLabel('left', 'мкВ')
        elif ch.startswith("ЭИ"):
            p.setLabel('left', 'мОм')
        elif ch.startswith("МТГ"):
            p.setLabel('left', 'г')
        p.enableAutoRange(axis='y')
        curve = p.plot()
        plots[ch] = p
        curves[ch] = curve

    def update():
        with lock:
            for ch in display_channels:
                data = channel_buffers[ch]
                if ch.startswith("МТГ"):
                    data = safe_inverse_mt(data)
                curves[ch].setData(data)

    timer = pg.QtCore.QTimer()
    timer.timeout.connect(update)
    timer.start(20)

    def key_pressed(event):
        global write_index
        key = event.key()
        if key == ord('N'):
            with lock:
                for ch in display_channels:
                    channel_buffers[ch][:] = 0
                write_index = 0
                save_buffer.clear()
            print("[ИНФО] Буферы и графики очищены.")
        elif key == ord('S'):
            with lock:
                df = pd.DataFrame(save_buffer)
                df = df[display_channels]
            import time
            timestamp = time.strftime("%Y_%m_%d_%H_%M_%S")
            df["Time (s)"] = np.arange(len(df)) / 500.0
            df.to_csv(f"remg_data_{timestamp}.csv", index=False)
            print(f"[ИНФО] REMG-данные сохранены: remg_data_{timestamp}.csv")
            with raw_lock:
                with open(f"raw_bytes_{timestamp}.txt", "w") as f:
                    f.write(' '.join(f"{b:02X}" for b in raw_bytes_buffer))
                raw_bytes_buffer.clear()
            print(f"[ИНФО] Сырые байты сохранены (HEX): raw_bytes_{timestamp}.txt")
            with lock:
                for ch in display_channels:
                    channel_buffers[ch] = np.zeros(WINDOW_SIZE)
                save_buffer.clear()
                write_index = 0
            print("[ИНФО] Буферы очищены после сохранения.")

    win.keyPressEvent = key_pressed

    sys.exit(app.exec_())