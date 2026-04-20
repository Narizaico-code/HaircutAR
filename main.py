import cv2
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import uvicorn
from ar_engine import AREngine
from haircut_fetcher import get_all_haircuts, fetch_haircut_image
import asyncio

app = FastAPI()
ar_engine = AREngine()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Estado global para el corte seleccionado
current_haircut_url = None

@app.get("/")
def read_root():
    return {"message": "HaircutAR API is running"}

@app.get("/haircuts")
def list_haircuts():
    return get_all_haircuts()

@app.post("/select-haircut/{haircut_id}")
def select_haircut(haircut_id: str):
    global current_haircut_url
    url = fetch_haircut_image(haircut_id)
    if url:
        current_haircut_url = url
        ar_engine.set_overlay_image(url)
        return {"status": "success", "url": url}
    return {"status": "error", "message": "Corte no encontrado"}


class HaircutImagePayload(BaseModel):
    imageBase64: str
    mimeType: str | None = None
    faceSummary: dict | str | None = None


@app.post("/select-haircut-base64")
def select_haircut_base64(payload: HaircutImagePayload):
    success = ar_engine.set_overlay_image_base64(payload.imageBase64, payload.mimeType)
    ar_engine.set_face_summary(payload.faceSummary)
    if success:
        return {"status": "success"}
    return {"status": "error", "message": "Imagen invalida"}

def generate_frames():
    camera = cv2.VideoCapture(0)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    try:
        while True:
            success, frame = camera.read()
            if not success:
                break

            frame = ar_engine.process_frame(frame)

            ret, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
            if not ret:
                continue

            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
    finally:
        camera.release()

@app.get("/video-feed")
def video_feed():
    return StreamingResponse(generate_frames(), media_type="multipart/x-mixed-replace; boundary=frame")


@app.websocket("/ws/camera")
async def camera_ws(websocket: WebSocket):
    await websocket.accept()
    camera = cv2.VideoCapture(0)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    if not camera.isOpened():
        await websocket.close(code=1011)
        return

    try:
        while True:
            success, frame = camera.read()
            if not success:
                await asyncio.sleep(0.03)
                continue

            frame = ar_engine.process_frame(frame)

            ret, buffer = cv2.imencode('.jpg', frame)
            if not ret:
                continue

            await websocket.send_bytes(buffer.tobytes())
            await asyncio.sleep(0.03)
    except (WebSocketDisconnect, asyncio.CancelledError):
        pass
    finally:
        camera.release()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
