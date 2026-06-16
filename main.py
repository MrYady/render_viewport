import cv2
import time
import requests
import base64
import json
from core.capturador_roi import obtener_recorte_interactivo
from core.stream_completo import capturar_frame_completo
from core.stream_ventana import capturar_frame_ventana

OLLAMA_URL = "http://localhost:11434/api/generate"
MODELO_VLM = "minicpm-v"

def enviar_a_ollama(matriz_pixeles):
    """Procesa la matriz numérica en la RAM y la envía de forma estricta a Ollama."""
    if matriz_pixeles is None:
        return
        
    print("\n[RAM] Comprimiendo matriz y codificando en Base64...")
    exito, buffer_jpeg = cv2.imencode('.jpg', matriz_pixeles, [int(cv2.IMWRITE_JPEG_QUALITY), 90])
    if not exito:
        print("[ERROR] Falló la conversión de la matriz.")
        return

    imagen_base64 = base64.b64encode(buffer_jpeg).decode('utf-8').replace('\n', '')

# PROMPTS MODIFICADOS PARA EVITAR LOS FILTROS DE SEGURIDAD
    system_prompt = (
        "Eres un software automatizado de OCR (Reconocimiento Óptico de Caracteres) y descripción de interfaces. "
        "Tu única tarea es transcribir el texto visible y listar los componentes gráficos de la imagen. "
        "Sé puramente descriptivo, objetivo y directo. No evalúes riesgos ni saludes."
    )
    
    user_prompt = (
        """ """
    )
    payload = {
        "model": MODELO_VLM,
        "prompt": user_prompt,
        "system": system_prompt,
        "images": [imagen_base64],
        "stream": True,
        "options": {
        "temperature": 0.1,     # 0.1 evita el congelamiento que causa el 0.0 en algunos modelos
        "num_predict": 150,     # Límite de palabras para que sea conciso
        "top_p": 0.4
        }
    }

    print(f"[IA] Consultando con {MODELO_VLM}...")
    try:
        respuesta = requests.post(OLLAMA_URL, json=payload, stream=True)
        respuesta.raise_for_status()
        print("\n--- INFORME DE LA IA ---")
        for linea in respuesta.iter_lines():
            if linea:
                json_linea = json.loads(linea.decode('utf-8'))
                print(json_linea.get("response", ""), end="", flush=True)
        print("\n------------------------\n")
    except Exception as e:
        print(f"\n[ERROR] No se pudo conectar con Ollama: {e}")

def menu():
    print("=========================================")
    print("       COPILOTO VISUAL LOCAL (VLM)       ")
    print("=========================================")
    print("1. Captura puntual por selección de ratón (ROI)")
    print("2. Streaming continuo de Pantalla Completa")
    print("3. Streaming continuo de Ventana Abierta (Chrome)")
    print("=========================================")
    opcion = input("Selecciona una opción (1-3): ")
    return opcion

if __name__ == "__main__":
    opcion = menu()

    if opcion == "1":
        # Función 1: Captura única por área
        matriz = obtener_recorte_interactivo()
        if matriz is not None:
            enviar_a_ollama(matriz)

    elif opcion == "2" or opcion == "3":
        nombre_ventana = ""
        if opcion == "3":
            nombre_ventana = input("Introduce el nombre de la ventana (ej. Chrome): ")

        print("\n[INFO] Iniciando Streaming a 3 FPS.")
        print("[TECLADO] Presiona 'F8' para enviar el frame actual a la IA.")
        print("[TECLADO] Presiona 'q' dentro de la ventana de video para salir.")
        
        cv2.namedWindow("Stream del Copiloto", cv2.WINDOW_NORMAL)
        
        # Búfer para guardar el último frame capturado en la RAM
        ultimo_frame_ram = None

        while True:
            if opcion == "2":
                # Función 2: Pantalla completa
                ultimo_frame_ram = capturar_frame_completo()
                error_msg = None
            else:
                # Función 3: Ventana específica
                ultimo_frame_ram, error_msg = capturar_frame_ventana(nombre_ventana)

            if error_msg:
                print(f"[AVISO] {error_msg}", end="\r")
                time.sleep(0.5)
                continue

            # Mostrar el stream visualizado de forma ligera
            frame_render = cv2.cvtColor(ultimo_frame_ram, cv2.COLOR_BGRA2BGR)
            cv2.putText(frame_render, "ESPACIO: Analizar con IA | q: Salir", (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.imshow("Stream del Copiloto", frame_render)

            # cv2.waitKey intercepta el teclado de forma estándar
            tecla = cv2.waitKey(333) & 0xFF 
            
            if tecla == ord('q'): # Si presionas la letra 'q', sale del stream
                break
            elif tecla == 32: # ¡CÓDIGO UNIVERSAL DE LA BARRA ESPACIADORA!
                print("\n[CAPTURA] ¡Barra Espaciadora detectada! Capturando frame de la RAM...")
                
                # Desviamos la matriz numérica guardada en memoria directo a la IA
                enviar_a_ollama(ultimo_frame_ram)

        cv2.destroyAllWindows()
        print("[INFO] Streaming cerrado.")