import time
from packet_parser import parse_packet

def process_thread(PACKET_SIZE, data_queue, queue_lock, raw_bytes_buffer, raw_lock, lock, channel_buffers, save_buffer, write_index, display_channels, WINDOW_SIZE):
    incoming_bytes = bytearray()
    packet_buffer = bytearray()
    mode = "searching"

    while True:
        try:
            try:
                with queue_lock:
                    if data_queue:
                        data = data_queue.popleft()
                    else:
                        data = None
                if data:
                    incoming_bytes += data
                else:
                    time.sleep(0.001)
                    continue
            except Exception as e:
                print(f"[ОШИБКА] Ошибка чтения из очереди: {e}")
                continue

            while incoming_bytes:
                if mode == "searching":
                    if len(incoming_bytes) >= PACKET_SIZE:
                        start_byte = incoming_bytes[0]
                        expected_byte = (start_byte + 1) % 256
                        if incoming_bytes[PACKET_SIZE - 1] == expected_byte:
                            print("[ИНФО] Стартовый байт подтверждён, переходим в режим работы.")
                            mode = "locked"
                            packet_buffer.clear()
                        else:
                            incoming_bytes.pop(0)
                    else:
                        break
                elif mode == "locked":
                    needed = PACKET_SIZE - len(packet_buffer)
                    packet_buffer += incoming_bytes[:needed]
                    incoming_bytes = incoming_bytes[needed:]

                    if len(packet_buffer) == PACKET_SIZE:
                        results = parse_packet(packet_buffer)
                        packet_buffer.clear()

                        frame_empty = True
                        for r in results:
                            if r["Name"] in display_channels and abs(r["VALUE"]) > 0:
                                frame_empty = False
                                break

                        if frame_empty:
                            print("[ПРЕДУПРЕЖДЕНИЕ] Обнуление данных. Возврат к поиску стартовой последовательности.")
                            mode = "searching"
                            break

                        with lock:
                            for r in results:
                                name = r["Name"]
                                value = r["VALUE"]
                                if name in channel_buffers:
                                    channel_buffers[name][write_index] = value

                            frame_data = {}
                            for ch in display_channels:
                                frame_data[ch] = channel_buffers[ch][write_index]
                            save_buffer.append(frame_data)
                            write_index = (write_index + 1) % WINDOW_SIZE
        except Exception:
            continue