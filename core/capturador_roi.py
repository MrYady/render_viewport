import cv2
import mss
import numpy as np

x_inicial, y_inicial = -1, -1
x_final, y_final = -1, -1
seleccionando = False
recorte_coordenadas = None

def manejador_raton(event, x, y, flags, param):
    global x_inicial, y_inicial, x_final, y_final, seleccionando, recorte_coordenadas
    if event == cv2.EVENT_LBUTTONDOWN:
        seleccionando = True
        x_inicial, y_inicial = x, y
        x_final, y_final = x, y
    elif event == cv2.EVENT_MOUSEMOVE:
        if seleccionando:
            x_final, y_final = x, y
    elif event == cv2.EVENT_LBUTTONUP:
        seleccionando = False
        x_final, y_final = x, y
        top_left_x = min(x_inicial, x_final)
        top_left_y = min(y_inicial, y_final)
        ancho = max(x_inicial, x_final) - top_left_x
        alto = max(y_inicial, y_final) - top_left_y

        if ancho > 5 and alto > 5:
            recorte_coordenadas = {"top": top_left_y, "left": top_left_x, "width": ancho, "height": alto}

def obtener_recorte_interactivo():
    global recorte_coordenadas
    recorte_coordenadas = None
    
    with mss.mss() as sct:
        monitor_completo = sct.monitors[1]
        captura_completa = sct.grab(monitor_completo)
        img_pantalla = np.array(captura_completa, dtype=np.uint8)
        img_guia = img_pantalla.copy()

        nombre_ventana = "Funcion 1: Selecciona la region con el raton - ESC para cancelar"
        cv2.namedWindow(nombre_ventana, cv2.WINDOW_NORMAL)
        cv2.setWindowProperty(nombre_ventana, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
        cv2.setMouseCallback(nombre_ventana, manejador_raton)

        while True:
            if seleccionando:
                img_guia = img_pantalla.copy()
                cv2.rectangle(img_guia, (x_inicial, y_inicial), (x_final, y_final), (0, 255, 0), 2)
            
            cv2.imshow(nombre_ventana, img_guia)
            key = cv2.waitKey(1) & 0xFF
            if key == 27:
                cv2.destroyAllWindows()
                return None
            if recorte_coordenadas is not None:
                cv2.destroyAllWindows()
                break

        limites_finales = {
            "top": monitor_completo["top"] + recorte_coordenadas["top"],
            "left": monitor_completo["left"] + recorte_coordenadas["left"],
            "width": recorte_coordenadas["width"],
            "height": recorte_coordenadas["height"]
        }
        return np.array(sct.grab(limites_finales), dtype=np.uint8)