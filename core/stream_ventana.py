import pygetwindow as gw
import mss
import numpy as np

def capturar_frame_ventana(nombre_ventana):
    ventanas = gw.getWindowsWithTitle(nombre_ventana)
    if not ventanas:
        return None, "Ventana no encontrada"
    
    ventana = ventanas[0]
    if ventana.isMinimized:
        return None, "Ventana minimizada"
        
    limites = {
        "top": ventana.top,
        "left": ventana.left,
        "width": ventana.width,
        "height": ventana.height
    }
    
    if limites["width"] <= 0 or limites["height"] <= 0:
        return None, "Dimensiones invalidas"

    with mss.mss() as sct:
        captura = sct.grab(limites)
        return np.array(captura, dtype=np.uint8), None