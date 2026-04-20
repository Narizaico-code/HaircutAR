import base64
import cv2
import numpy as np
import requests

class AREngine:
    def __init__(self):
        self.face_mesh = None
        try:
            import mediapipe as mp
            self.face_mesh = mp.solutions.face_mesh.FaceMesh(
                static_image_mode=False,
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
        except Exception as exc:
            print(f"MediaPipe no disponible, usando modo basico: {exc}")
        self.overlay_image = None
        self.face_summary = None

    def _decode_image_bytes(self, image_bytes):
        if not image_bytes:
            return None
        data = np.frombuffer(image_bytes, dtype=np.uint8)
        decoded = cv2.imdecode(data, cv2.IMREAD_UNCHANGED)
        if decoded is None:
            return None

        if len(decoded.shape) == 2:
            return cv2.cvtColor(decoded, cv2.COLOR_GRAY2BGRA)
        if decoded.shape[2] == 3:
            return cv2.cvtColor(decoded, cv2.COLOR_BGR2BGRA)
        return decoded

    def set_overlay_image(self, image_url):
        """
        Descarga y prepara la imagen PNG con transparencia para el overlay.
        """
        try:
            response = requests.get(image_url)
            self.overlay_image = self._decode_image_bytes(response.content)
        except Exception as e:
            print(f"Error cargando imagen de overlay: {e}")
            self.overlay_image = None

    def set_overlay_image_base64(self, image_base64, mime_type=None):
        """
        Carga una imagen base64 para usar como overlay.
        """
        try:
            if not image_base64:
                self.overlay_image = None
                return False

            raw = str(image_base64).strip()
            if raw.startswith('data:'):
                raw = raw.split(',', 1)[-1]
            raw = ''.join(raw.split())

            image_bytes = base64.b64decode(raw)
            self.overlay_image = self._decode_image_bytes(image_bytes)
            return True
        except Exception as e:
            print(f"Error cargando overlay base64: {e}")
            self.overlay_image = None
            return False

    def set_face_summary(self, summary):
        self.face_summary = summary

    def process_frame(self, frame):
        """
        Procesa un frame de video, detecta la cara y aplica el overlay del pelo.
        """
        if self.overlay_image is None:
            return frame
        h, w, _ = frame.shape

        if self.face_mesh is None:
            overlay_w = int(w * 0.6)
            overlay_h = int(overlay_w * (self.overlay_image.shape[0] / self.overlay_image.shape[1]))
            resized_overlay = cv2.resize(self.overlay_image, (overlay_w, overlay_h))
            top_left_x = (w - overlay_w) // 2
            top_left_y = int(h * 0.08)
            frame = self._apply_overlay(frame, resized_overlay, top_left_x, top_left_y)
            return self._draw_summary(frame)

        results = self.face_mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if not results.multi_face_landmarks:
            return frame

        landmarks = results.multi_face_landmarks[0].landmark
        forehead = landmarks[10]
        left_temple = landmarks[234]
        right_temple = landmarks[454]

        center_x = int(forehead.x * w)
        center_y = int(forehead.y * h)

        temple_dist = np.sqrt((left_temple.x - right_temple.x)**2 + (left_temple.y - right_temple.y)**2) * w
        overlay_w = int(temple_dist * 2.5)
        overlay_h = int(overlay_w * (self.overlay_image.shape[0] / self.overlay_image.shape[1]))

        resized_overlay = cv2.resize(self.overlay_image, (overlay_w, overlay_h))
        top_left_x = center_x - overlay_w // 2
        top_left_y = center_y - int(overlay_h * 0.7)

        frame = self._apply_overlay(frame, resized_overlay, top_left_x, top_left_y)
        return self._draw_summary(frame)

    def _apply_overlay(self, frame, overlay, top_left_x, top_left_y):
        h, w, _ = frame.shape
        overlay_h, overlay_w = overlay.shape[:2]

        x1 = max(top_left_x, 0)
        y1 = max(top_left_y, 0)
        x2 = min(top_left_x + overlay_w, w)
        y2 = min(top_left_y + overlay_h, h)

        if x1 >= x2 or y1 >= y2:
            return frame

        overlay_x1 = x1 - top_left_x
        overlay_y1 = y1 - top_left_y
        overlay_x2 = overlay_x1 + (x2 - x1)
        overlay_y2 = overlay_y1 + (y2 - y1)

        roi = frame[y1:y2, x1:x2]
        overlay_roi = overlay[overlay_y1:overlay_y2, overlay_x1:overlay_x2]

        alpha = overlay_roi[:, :, 3:4] / 255.0
        blended = (1 - alpha) * roi + alpha * overlay_roi[:, :, :3]
        frame[y1:y2, x1:x2] = blended.astype(np.uint8)
        return frame

    def _draw_summary(self, frame):
        text = self._summary_text()
        if not text:
            return frame

        lines = text.split("\n")
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.5
        thickness = 1
        padding = 8
        line_height = 18

        max_width = 0
        for line in lines:
            size = cv2.getTextSize(line, font, font_scale, thickness)[0]
            max_width = max(max_width, size[0])

        box_width = max_width + padding * 2
        box_height = line_height * len(lines) + padding * 2

        x = 16
        y = 16
        cv2.rectangle(frame, (x, y), (x + box_width, y + box_height), (0, 0, 0), -1)
        cv2.rectangle(frame, (x, y), (x + box_width, y + box_height), (255, 255, 255), 1)

        for i, line in enumerate(lines):
            baseline_y = y + padding + (i + 1) * line_height - 4
            cv2.putText(frame, line, (x + padding, baseline_y), font, font_scale, (255, 255, 255), thickness)

        return frame

    def _summary_text(self):
        summary = self.face_summary
        if not summary:
            return ''
        if isinstance(summary, str):
            return summary

        parts = []
        face_shape = summary.get('faceShape') or summary.get('formaCara')
        hair_texture = summary.get('hairTexture') or summary.get('texturaCabello')
        hair_color = summary.get('hairColor') or summary.get('colorCabello')
        facial_lines = summary.get('facialLines') or summary.get('lineasFaciales')
        style = summary.get('recommendedHaircutStyle') or summary.get('estiloCorteRecomendado')

        if face_shape:
            parts.append(f"Forma: {face_shape}")
        if hair_texture:
            parts.append(f"Textura: {hair_texture}")
        if hair_color:
            parts.append(f"Color: {hair_color}")
        if facial_lines:
            parts.append(f"Lineas: {facial_lines}")
        if style:
            parts.append(f"Estilo: {style}")

        return "\n".join(parts)
