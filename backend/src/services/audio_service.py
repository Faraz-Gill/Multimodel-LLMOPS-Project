import os
import logging
import ffmpeg
from faster_whisper import WhisperModel

logger = logging.getLogger("audio-service")


class AudioService:
    def __init__(self, model_size: str = "base"):
        self._model = None
        self._model_size = model_size

    def _get_model(self) -> WhisperModel:
        if self._model is None:
            logger.info(f"Loading Whisper model: {self._model_size}")
            self._model = WhisperModel(self._model_size, device="cpu", compute_type="int8")
        return self._model

    def extract_audio_from_video(self, video_path: str) -> str:
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video not found: {video_path}")
        audio_path = os.path.splitext(video_path)[0] + "_audio.wav"
        (
            ffmpeg.input(video_path)
            .output(audio_path, ac=1, ar=16000, format="wav", vn=None)
            .overwrite_output()
            .run(quiet=True)
        )
        logger.info(f"Extracted audio → {audio_path}")
        return audio_path

    def transcribe_audio(self, audio_path: str) -> str:
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio not found: {audio_path}")
        model = self._get_model()
        segments, info = model.transcribe(audio_path, beam_size=5, vad_filter=True)
        lines = [s.text.strip() for s in segments if s.text.strip()]
        transcript = " ".join(lines)
        logger.info(f"Transcribed {audio_path}: lang={info.language}, {len(transcript)} chars")
        return transcript