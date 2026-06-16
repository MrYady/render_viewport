# 👁️ Local Screen Vision Copilot - Sistema Omnivisión Local

Este proyecto implementa un sistema avanzado de **Screen Scraping e Inferencia Multimodal Local**. Permite interceptar datos numéricos directamente desde el búfer de la GPU/Sistema Operativo (Framebuffer) en la memoria RAM, aislar regiones específicas de interés (ROI) mediante coordenadas matemáticas e interpretar el contenido visual (errores de código, interfaces, excepciones) utilizando Modelos de Lenguaje Multimodal (VLM) en local a través de **Ollama**.

---

## 🔬 1. Investigación y Fundamento Técnico

### El Problema Tradicional
La mayoría de sistemas de análisis de pantalla guardan capturas de forma persistente en el almacenamiento (`.png` o `.jpg`), lo que genera una alta latencia de Entrada/Salida (I/O), degradación de las unidades de estado sólido (SSD) y cuellos de botella críticos imposibles de escalar a procesamiento en tiempo real.

### Nuestra Solución: Flujo Lineal en RAM
Este software intercepta los bytes puros antes de la compresión. El sistema operativo entrega un array unidimensional plano en formato **BGRA** (Blue, Green, Red, Alpha), donde cada píxel ocupa exactamente **4 bytes**.

Para la interpretación matemática, el script utiliza **NumPy** para moldear esa tira plana y transformarla en una **matriz tridimensional** bajo la estructura:
$$\text{Matriz} = (\text{Alto}, \text{Ancho}, \text{Canales de Color})$$

### Límites Espaciales y Región de Interés (ROI)
Para maximizar la eficiencia y eliminar la información innecesaria de la pantalla completa (como fondos de escritorio o ventanas en segundo plano), delimitamos un cuadro mediante coordenadas:

* `top` ($Y$ inicial) y `left` ($X$ inicial)
* `width` ($W$, Ancho en píxeles)
* `height` ($H$, Alto en píxeles)

La posición exacta de un píxel en memoria se consulta indexando `matriz[Y, X]`, evitando cualquier renderizado secundario y enviando a la IA un paquete optimizado en memoria RAM bajo la fórmula:
$$\text{Tamaño en Bytes} = \text{Ancho} \times \text{Alto} \times 4$$

---

## 🛠️ 2. Arquitectura de las Tres Funciones Core

El sistema unifica el procesamiento de vídeo y datos matriciales dividiendo el programa en tres modalidades tácticas independientes:

1. **Captura Puntual Interactiva (ROI con Ratón):** Intercepta y congela la pantalla en un milisegundo mediante una interfaz táctica ligera de OpenCV. El usuario dibuja el recuadro sobre el error y el script extrae únicamente los bytes de ese sector, aislando el ruido externo del monitor.
2. **Streaming Optimizado de Pantalla Completa:** Mantiene un bucle asíncrono de baja latencia regulado rígidamente a baja tasa de refresco (3 FPS estables) para evitar el estrangulamiento térmico o cuellos de botella de VRAM en la GPU local.
3. **Streaming y Anclaje Dinámico de Ventana Abierta:** El orquestador interactúa nativamente con las APIs del sistema operativo para engancharse al identificador único de una ventana activa (ej. *Google Chrome* o *Visual Studio*). Si el usuario desplaza o redimensiona la aplicación, el script recalcula matemáticamente los límites en tiempo real e ignora dinámicamente todo el contorno periférico del monitor.

---

## 📊 3. Pipeline Asíncrono de Inferencia (Disparo por Demanda)

Para que el análisis por Inteligencia Artificial sea viable localmente sin congelar el flujo de trabajo, se separó la arquitectura en dos carriles de memoria paralelos:

* **El Ojo (Hilo de Captura):** Extrae continuamente las matrices numéricas y actualiza la ventana visual en un bucle sin llamadas de red.
* **El Cerebro (Inferencia Local):** Permanece latente en memoria. Al presionar el activador universal de la **Barra Espaciadora**, congela la matriz exacta del fotograma en ese milisegundo, la procesa a JPEG directo en RAM (Zero-Disk I/O), la convierte a texto plano Base64 y la inyecta de forma asíncrona a la API de Ollama configurada bajo una temperatura estricta de `0.1` para eliminar alucinaciones.

---

## 📂 4. Estructura del Proyecto

```text
copiloto-visual-local/
│
├── core/
│   ├── __init__.py
│   ├── capturador_roi.py   # Función 1: Selección interactiva del ratón
│   ├── stream_completo.py  # Función 2: Captura en ráfagas de pantalla completa
│   └── stream_ventana.py   # Función 3: Anclaje y tracking de ventanas dinámicas
│
├── pruebas/                # aboratorio de pruebas
│   ├── __init__.py
│   ├── capturador.py   
│   └── conexion_ia.py   
│
├── main.py                 # Orquestador maestro, servidor local y control del teclado
├── .gitignore              # Exclusión de cachés (__pycache__) y binarios locales
├── requirements.txt        # Dependencias estrictas del entorno virtual
└── README.md               # Especificación técnica del sistema