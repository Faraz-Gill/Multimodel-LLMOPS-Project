import os
import logging
import cv2
import logfire

logger = logging.getLogger("frame-service")


class VideoFrameService:
    """Extract sampled frames from a video using OpenCV."""

    def __init__(self, sample_seconds: float = 2.0, max_frames: int = 30):
        self.sample_seconds = sample_seconds
        self.max_frames = max_frames

    def extract_frames(self, video_path: str, out_dir: str) -> list[dict]:
        with logfire.span("cv.extract_frames", video_path=video_path):
            if not os.path.exists(video_path):
                raise FileNotFoundError(f"Video not found: {video_path}")
            os.makedirs(out_dir, exist_ok=True)

            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                raise Exception(f"OpenCV could not open video: {video_path}")

            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            step = max(1, int(fps * self.sample_seconds))

            frames = []
            idx = 0
            saved = 0
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                if idx % step == 0 and saved < self.max_frames:
                    ts = round(idx / fps, 2)
                    path = os.path.join(out_dir, f"frame_{saved:04d}_{ts:.2f}s.jpg")
                    cv2.imwrite(path, frame)
                    frames.append({"path": path, "timestamp": ts})
                    saved += 1
                idx += 1
            cap.release()

            logger.info(f"[FrameExtractor] Extracted {len(frames)} frames from {video_path} (fps={fps})")
            logfire.info("Frames extracted", count=len(frames), fps=fps)
            return frames