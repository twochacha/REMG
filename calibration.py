import numpy as np
from scipy.interpolate import PchipInterpolator

counts = np.array([900, 1200, 1500, 1600, 1800, 2400, 2550, 2900, 3100, 3240, 3350, 3450])
masses = np.array([10, 15, 20, 30, 50, 70, 100, 150, 200, 300, 400, 500])
interp_pchip = PchipInterpolator(counts, masses)

def safe_inverse_mt(data):
    return interp_pchip(data)