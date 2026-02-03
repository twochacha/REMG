MODALITY_MAP = {}
for ch in range(1, 13):
    MODALITY_MAP[(0x01, ch)] = (f"ЭМГ {ch}", 3)
for ch in range(1, 13):
    MODALITY_MAP[(0x02, ch)] = (f"ЭИ {ch}", 3)
for ch in range(1, 13):
    MODALITY_MAP[(0x03, ch)] = (f"МТГ {ch}", 2)