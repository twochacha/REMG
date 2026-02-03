import serial

def read_thread(SERIAL_PORT, BAUD_RATE, PACKET_SIZE, data_queue, queue_lock, raw_bytes_buffer, raw_lock):
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0)
    buf = bytearray(PACKET_SIZE)
    mv = memoryview(buf)
    try:
        while True:
            n = ser.readinto(mv)
            if n:
                chunk = bytes(buf[:n])
                with queue_lock:
                    data_queue.append(chunk)
                with raw_lock:
                    raw_bytes_buffer.extend(chunk)
    except serial.SerialException as e:
        print(f"[ОШИБКА] COM-порт: {e}")