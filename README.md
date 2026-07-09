# HaircutAR — ⚠️ DEPRECADO (jubilado)

> **Este microservicio en Python ya no se usa.** La prueba de corte en AR se
> reimplementó **100% en el navegador** dentro del frontend principal
> `HaircutFiveFriendsFrontend` (ruta `/client/probar-corte`).
> El código se conserva solo como referencia histórica.

## Por qué se jubiló

Este servicio (FastAPI + OpenCV + MediaPipe) tenía tres problemas de raíz, **de diseño**:

1. **Capturaba la cámara en el SERVIDOR** (`cv2.VideoCapture(0)` en `main.py`) y
   transmitía el video por MJPEG/WebSocket. Eso solo funciona en `localhost` con una
   webcam física conectada al servidor, iba **muy lento** (codificar JPEG por frame en
   Python + viaje por red, encima por ngrok) y **nunca usaba la GPU**. El lag no venía
   del hardware del cliente, sino de esta arquitectura.
2. **Usaba la API legacy** `mediapipe.solutions.face_mesh` (deprecada) en lugar de la
   MediaPipe **Tasks API**, y **desaprovechaba** la matriz de transformación facial.
3. **Superponía el retrato completo y opaco** que genera `/analize` (sin transparencia
   ni segmentación de pelo) y sin rotación de cabeza → "pegaba la foto de la persona"
   en vez de adaptar el corte.

## Qué lo reemplaza

Una feature **en el navegador** (sin servicio Python), acelerada por GPU (WebGL/WASM):

- **Captura:** `getUserMedia` (webcam del cliente).
- **Seguimiento:** `@mediapipe/tasks-vision` **FaceLandmarker** (landmarks + matriz de pose).
- **Recorte del pelo:** `@mediapipe/tasks-vision` **ImageSegmenter** (modelo selfie
  multiclass) sobre el retrato de `/analize` → solo el cabello con transparencia.
- **Composición:** `<canvas>` que ancla el pelo a la cabeza (posición, escala, roll y
  giro aproximado). Preparado para una Fase 2 con Three.js (3D + oclusión).

Código nuevo en `HaircutFiveFriendsFrontend/src/`:
`features/ar-tryon/` (página, hook de cámara, canvas) y `shared/ar/`
(`faceLandmarker.js`, `hairSegmentation.js`, `vision.js`).

---

_Archivos originales (`main.py`, `ar_engine.py`, `haircut_fetcher.py`) se mantienen sin
cambios solo para consulta. No los ejecutes en producción._
