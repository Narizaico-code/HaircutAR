# AI Development Log - HaircutAR (Python)

> ⚠️ **DEPRECADO (jubilado).** Este servicio en Python fue reemplazado por una
> implementación de AR **100% en el navegador** dentro de `HaircutFiveFriendsFrontend`
> (`/client/probar-corte`). Ver `README.md` para el detalle. El log de abajo es histórico.

**Fecha:** 19 de Abril de 2026
**Estado:** Motor AR y API base completados.

## Especificaciones Técnicas
Sistema de Realidad Aumentada para "probarse" cortes de cabello en tiempo real.

### Componentes Implementados:
1. **Motor AR (`ar_engine.py`):**
   - **Landmarks:** Utiliza `MediaPipe Face Mesh` (468 puntos 3D).
   - **Transformaciones:** Cálculo dinámico de escala y posición basado en los puntos de las sienes (234, 454) y la frente (10).
   - **Overlay:** Aplicación de imágenes PNG con canal alpha mediante OpenCV.

2. **Servidor API (`main.py`):**
   - **FastAPI:** Manejo de rutas asíncronas.
   - **Streaming:** Endpoint `/video-feed` que transmite video MJPEG procesado.
   - **Interacción:** Endpoint `/select-haircut` para cambiar el overlay dinámicamente.

3. **Integración de Datos (`haircut_fetcher.py`):**
   - Conexión con el backend de la barbería (`HaircutFiveFriends`) para obtener URLs de imágenes de cortes reales.

### Requisitos de Ejecución:
- Python 3.10+
- Webcam conectada.
- Librerías: `fastapi`, `uvicorn`, `opencv-python`, `mediapipe`, `numpy`.
- El backend de la barbería debe estar corriendo en el puerto 3006.
