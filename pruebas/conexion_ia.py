import cv2
import mss
import numpy as np
import requests
import base64
import json

# --- CONFIGURACIÓN DE OLLAMA ---
OLLAMA_URL = "http://localhost:11434/api/generate"
MODELO_VLM = "llava:7b" # Cambiar a "llava:13b" si usas la versión mayor

# --- VARIABLES GLOBALES PARA EL RATÓN ---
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
    global recorte_coordenadas, x_inicial, y_inicial, x_final, y_final
    recorte_coordenadas = None
    
    with mss.mss() as sct:
        monitor_completo = sct.monitors[1]
        captura_completa = sct.grab(monitor_completo)
        img_pantalla = np.array(captura_completa, dtype=np.uint8)
        img_guia = img_pantalla.copy()

        nombre_ventana = "Selecciona el error (Arrastra y suelta) - ESC para cancelar"
        cv2.namedWindow(nombre_ventana, cv2.WINDOW_NORMAL)
        cv2.setWindowProperty(nombre_ventana, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
        cv2.setMouseCallback(nombre_ventana, manejador_raton)

        print("[INFO] Selecciona el área con el ratón...")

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
        
        datos_recorte = sct.grab(limites_finales)
        return np.array(datos_recorte, dtype=np.uint8)

# --- NUEVA FUNCIÓN: PROCESAMIENTO Y ENVÍO A IA ---
def analizar_matriz_con_ia(matriz_píxeles):
    print("[INFO] Convirtiendo matriz numérica de RAM a formato compatible...")
    
    # 1. Asegurar una compresión JPEG limpia y de alta calidad en memoria
    params = [int(cv2.IMWRITE_JPEG_QUALITY), 95]
    exito, buffer_jpeg = cv2.imencode('.jpg', matriz_píxeles, params)
    if not exito:
        print("[ERROR] No se pudo procesar la matriz de imágenes.")
        return

    # 2. Convertir a Base64 y limpiar cualquier salto de línea residual
    imagen_base64 = base64.b64encode(buffer_jpeg).decode('utf-8').replace('\n', '')

    # 3. Separar las reglas del sistema del prompt del usuario para evitar alucinaciones
    instrucciones_sistema = (
"""                Analiza la captura de pantalla provista. Genera un reporte técnico estructural e inmediato.\n
                CUMPLE ESTRICTAMENTE LAS SIGUIENTES REGLAS:\n
                1. PROHIBIDO: No saludes, no te presentes, no digas qué eres, ni agregues introducciones o conclusiones.\n
                2. PROHIBIDO: No justifiques lo que no ves, no hables de la resolución o del ángulo de la cámara.\n
                3. FORMATO EXCLUSIVO: Responde únicamente usando una lista con viñetas estructurada de la siguiente forma:\n
                    - [Ubicación Espacial]: Descripción exacta del elemento o texto detectado.\n
                4. IDIOMA: Español, técnico y directo al grano. Sé lo más breve posible."""
    )

    prompt_usuario = (
        "Analiza la captura provista y genera una lista estricta con este formato:\n"
        "- [Ubicación Espacial]: Elemento detectado.\n"
        "No agregues nada más. Sé directo."
    )

    # 4. Estructura limpia para la API
    payload = {
        "model": MODELO_VLM,
        "prompt": prompt_usuario,
        "system": instrucciones_sistema, # Esto obliga al modelo a seguir el rol de forma estricta
        "images": [imagen_base64],
        "stream": True,
        "options": {
            "temperature": 0.0,      # Cero absoluto para eliminar la 'creatividad' y alucinaciones
            "top_k": 1,
            "top_p": 0.1
        }
    }

    print(f"[IA] Enviando bytes al modelo '{MODELO_VLM}'...")
    
    try:
        respuesta = requests.post(OLLAMA_URL, json=payload, stream=True)
        respuesta.raise_for_status()
        
        print("\n--- ANALISIS REAL DE LA PANTALLA ---")
        for linea in respuesta.iter_lines():
            if linea:
                json_linea = json.loads(linea.decode('utf-8'))
                palabra = json_linea.get("response", "")
                print(palabra, end="", flush=True)
        print("\n------------------------------------\n")
        
    except requests.exceptions.ConnectionError:
        print("[ERROR] No se pudo conectar con Ollama.")
    except Exception as e:
        print(f"[ERROR] Fallo en la petición: {e}")


# --- FLUJO PRINCIPAL ---
if __name__ == "__main__":
    # Capturar el fragmento de pantalla numérico
    matriz_pantalla = obtener_recorte_interactivo()
    
    if matriz_pantalla is not None:
        # Prompt maestro para análisis de errores o interfaces
        prompt = (
            """
                Analiza la captura de pantalla provista. Genera un reporte técnico estructural e inmediato.\n
                CUMPLE ESTRICTAMENTE LAS SIGUIENTES REGLAS:\n
                1. PROHIBIDO: No saludes, no te presentes, no digas qué eres, ni agregues introducciones o conclusiones.\n
                2. PROHIBIDO: No justifiques lo que no ves, no hables de la resolución o del ángulo de la cámara.\n
                3. FORMATO EXCLUSIVO: Responde únicamente usando una lista con viñetas estructurada de la siguiente forma:\n
                    - [Ubicación Espacial]: Descripción exacta del elemento o texto detectado.\n
                4. IDIOMA: Español, técnico y directo al grano. Sé lo más breve posible.
        """
        )
        
        # Enviar los datos puros a la IA
        analizar_matriz_con_ia(matriz_pantalla)