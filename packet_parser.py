from modality_map import MODALITY_MAP

def parse_packet(packet):
    results = []
    i = 0
    while i < len(packet):
        header = packet[i]
        M = (header & 0b11100000) >> 5
        ID = header & 0b00011111
        key = (M, ID)
        i += 1
        if key in MODALITY_MAP:
            name, length = MODALITY_MAP[key]
            if i + length <= len(packet):
                value = int.from_bytes(packet[i:i+length], byteorder='little', signed=True)
                results.append({"Name": name, "VALUE": value})
                i += length
            else:
                break
        else:
            break
    return results