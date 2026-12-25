import os
import logging
import logfire
from ultralytics import YOLO

logger = logging.getLogger("detection-service")


class DetectionService:
    """Run fine-tuned YOLO11 logo detection on images and return timestamped detections."""

    def __init__(self, model_path: str, confidence: float = 0.35):
        self.model_path = model_path
        self.confidence = confidence
        self._model = None

    def _get_model(self):
        if self._model is None:
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(
                    f"YOLO model not found at {self.model_path}. "
                    f"Run download or place fine-tuned weights at this path."
                )
            with logfire.span("cv.load_yolo", model_path=self.model_path):
                self._model = YOLO(self.model_path)
                logger.info(f"Loaded YOLO model: {self.model_path}")
        return self._model

    def detect(self, image_path: str, timestamp: float | None = None) -> list[dict]:
        with logfire.span("cv.detect", image_path=image_path, timestamp=timestamp):
            model = self._get_model()
            results = model.predict(image_path, conf=self.confidence, verbose=False)
            out = []
            for r in results:
                names = r.names
                for box in r.boxes:
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    xyxy = [float(x) for x in box.xyxy[0]]
                    out.append({
                        "label": names.get(cls_id, str(cls_id)),
                        "confidence": round(conf, 3),
                        "bbox": [round(v, 1) for v in xyxy],
                        "timestamp": timestamp,
                        "frame_path": image_path,
                    })
            logger.info(f"[VisualDetect] {len(out)} detections in {os.path.basename(image_path)}")
            logfire.info("Detection complete", count=len(out))
            return out