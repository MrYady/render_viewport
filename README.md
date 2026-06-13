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

La posición exacta de un píxel en memoria se consulta indexando `matriz[Y, X]`, evitando cualquier renderizado secundario y enviando a la IA un paquete optimizado en memoria RAM.

---

## 📂 2. Estructura del Proyecto

```text
├── .gitignore               # Archivos excluidos (entornos virtuales, cachés de VS)
├── README.md                # Documentación principal del sistema
├── requirements.txt         # Dependencias del entorno de Python
├── capturador.py            # Archivo de pruebas: Selección interactiva y volcado numérico
└── conexion_ia.py           # Pipeline principal: Conexión de matriz en RAM con Ollama VLM
```