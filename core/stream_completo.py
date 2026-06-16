import cv2
import mss
import numpy as np

def capturar_frame_completo():
    with mss.mss() as sct:
        monitor_completo = sct.monitors[1]
        captura = sct.grab(monitor_completo)
        # Convertimos directamente a array numérico de NumPy en RAM
        return np.array(captura, dtype=np.uint8)