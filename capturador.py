import cv2
import mss
import numpy as np

# Variables globales para rastrear el mouse
x_inicial, y_inicial = -1, -1
x_final, y_final = -1, -1
seleccionando = False
recorte_coordenadas = None

def manejador_raton(event, x, y, flags, param):
    """
    Detecta los clics y el arrastre del ratón para definir el cuadro de selección.
    """
    global x_inicial, y_inicial, x_final, y_final, seleccionando, recorte_coordenadas

    # Al presionar el clic izquierdo, fijamos el punto de origen (X, Y)
    if event == cv2.EVENT_LBUTTONDOWN:
        seleccionando = True
        x_inicial, y_inicial = x, y
        x_final, y_final = x, y

    # Mientras se arrastra el ratón, actualizamos las coordenadas finales
    elif event == cv2.EVENT_MOUSEMOVE:
        if seleccionando:
            x_final, y_final = x, y

    # Al soltar el clic, terminamos la selección y calculamos los límites definitivos
    elif event == cv2.EVENT_LBUTTONUP:
        seleccionando = False
        x_final, y_final = x, y
        
        # Aseguramos que 'top-left' y 'bottom-right' sean correctos sin importar la dirección del arrastre
        top_left_x = min(x_inicial, x_final)
        top_left_y = min(y_inicial, y_final)
        bottom_right_x = max(x_inicial, x_final)
        bottom_right_y = max(y_inicial, y_final)
        
        ancho = bottom_right_x - top_left_x
        alto = bottom_right_y - top_left_y

        # Solo guardamos si el cuadro tiene un tamaño válido (evita clics accidentales)
        if ancho > 5 and alto > 5:
            recorte_coordenadas = {
                "top": top_left_y,
                "left": top_left_x,
                "width": ancho,
                "height": alto
            }

def obtener_recorte_interactivo():
    """
    Toma una captura completa instantánea, permite al usuario seleccionar el área
    y devuelve la matriz numérica del área recortada.
    """
    global recorte_coordenadas, x_inicial, y_inicial, x_final, y_final
    recorte_coordenadas = None # Reiniciar selección
    
    with mss.mss() as sct:
        # 1. Captura rápida de la pantalla completa (Buffer primario)
        monitor_completo = sct.monitors[1] # Monitor principal
        captura_completa = sct.grab(monitor_completo)
        img_pantalla = np.array(captura_completa, dtype=np.uint8)
        
        # Clonamos la imagen para dibujar encima el cuadro guía sin alterar los píxeles originales
        img_guia = img_pantalla.copy()

        # 2. Crear ventana interactiva en pantalla completa
        nombre_ventana = "Selecciona el area del error (Arrastra y suelta) - ESC para cancelar"
        cv2.namedWindow(nombre_ventana, cv2.WINDOW_NORMAL)
        cv2.setWindowProperty(nombre_ventana, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
        cv2.setMouseCallback(nombre_ventana, manejador_raton)

        print("[INFO] Ventana de selección abierta. Dibuja un cuadro sobre la pantalla...")

        while True:
            # Si el usuario está arrastrando el ratón, dibujamos el rectángulo en tiempo real
            if seleccionando:
                img_guia = img_pantalla.copy()
                # Dibujamos un rectángulo verde (BGR: 0, 255, 0) con grosor de 2 píxeles
                cv2.rectangle(img_guia, (x_inicial, y_inicial), (x_final, y_final), (0, 255, 0), 2)
            
            cv2.imshow(nombre_ventana, img_guia)

            # Escuchar teclado: 27 es la tecla 'ESC' o romper el bucle si ya tenemos coordenadas válidas
            key = cv2.waitKey(1) & 0xFF
            if key == 27: # Cancelar
                print("[INFO] Selección cancelada por el usuario.")
                cv2.destroyAllWindows()
                return None, None
            
            if recorte_coordenadas is not None:
                # El usuario soltó el ratón y definió el área
                cv2.destroyAllWindows()
                break

        # 3. Extraer los datos numéricos puros ÚNICAMENTE del área seleccionada
        # Ajustamos las coordenadas sumando el offset del monitor por si usas múltiples pantallas
        limites_finales = {
            "top": monitor_completo["top"] + recorte_coordenadas["top"],
            "left": monitor_completo["left"] + recorte_coordenadas["left"],
            "width": recorte_coordenadas["width"],
            "height": recorte_coordenadas["height"]
        }
        
        # Volvemos a consultar el búfer pero solo en la región delimitada (Extremadamente rápido)
        datos_recorte = sct.grab(limites_finales)
        matriz_recorte = np.array(datos_recorte, dtype=np.uint8)
        
        return limites_finales, matriz_recorte

# --- PRUEBA DEL MÓDULO ---
if __name__ == "__main__":
    coordenadas, matriz = obtener_recorte_interactivo()
    
    if matriz is not None:
        print("\n--- ¡DATOS CAPTURADOS CON ÉXITO! ---")
        print(f"Límites del cuadro (Coordenadas): {coordenadas}")
        print(f"Forma geométrica de la matriz (Alto, Ancho, Canales BGRA): {matriz.shape}")
        print(f"Cantidad total de píxeles procesados: {matriz.shape[0] * matriz.shape[1]}")
        print(f"Muestra numérica del primer píxel (Esquina superior izquierda): {matriz[0, 0]}")
        
        # Opcional: Mostrarle al usuario lo que la IA va a recibir para confirmar que funciona
        cv2.imshow("Lo que vera la IA", matriz)
        cv2.waitKey(0)
        cv2.destroyAllWindows()