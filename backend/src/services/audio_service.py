import os
import logging
import ffmpeg
from faster_whisper import WhisperModel
import logfire

logger = logging.getLogger("audio-service")


class AudioService:
    def __init__(self, model_size: str = "base"):
        self._model = None
        self._model_size = model_size

    def _get_model(self) -> WhisperModel:
        if self._model is None:
            with logfire.span("audio.load_whisper_model", model_size=self._model_size):
                logger.info(f"Loading Whisper model: {self._model_size}")
                try:
                    self._model = WhisperModel(
                        self._model_size, device="cpu", compute_type="int8"
                    )
                    logfire.info(
                        "Whisper model loaded",
                        model_size=self._model_size,
                        device="cpu",
                        compute_type="int8",
                    )
                except Exception as e:
                    logfire.error(f"Failed to load Whisper model: {e}")
                    raise
        return self._model

    def extract_audio_from_video(self, video_path: str) -> str:
        with logfire.span("audio.extract_from_video", video_path=video_path):
            if not os.path.exists(video_path):
                logfire.error(f"Video not found: {video_path}")
                raise FileNotFoundError(f"Video not found: {video_path}")

            audio_path = os.path.splitext(video_path)[0] + "_audio.wav"
            try:
                (
                    ffmpeg.input(video_path)
                    .output(audio_path, ac=1, ar=16000, format="wav", vn=None)
                    .overwrite_output()
                    .run(quiet=True)
                )
                size_kb = os.path.getsize(audio_path) / 1024 if os.path.exists(audio_path) else 0
                logger.info(f"Extracted audio → {audio_path}")
                logfire.info(
                    "FFmpeg audio extraction complete",
                    audio_path=audio_path,
                    size_kb=round(size_kb, 1),
                )
                return audio_path
            except Exception as e:
                logfire.error(f"FFmpeg extraction failed: {e}")
                raise

    def transcribe_audio(self, audio_path: str) -> str:
        with logfire.span("audio.transcribe", audio_path=audio_path):
            if not os.path.exists(audio_path):
                logfire.error(f"Audio not found: {audio_path}")
                raise FileNotFoundError(f"Audio not found: {audio_path}")

            try:
                model = self._get_model()
                segments, info = model.transcribe(
                    audio_path, beam_size=5, vad_filter=True
                )
                lines = [s.text.strip() for s in segments if s.text.strip()]
                transcript = " ".join(lines)

                logger.info(
                    f"Transcribed {audio_path}: lang={info.language}, {len(transcript)} chars"
                )
                logfire.info(
                    "Whisper transcription complete",
                    language=info.language,
                    language_probability=round(info.language_probability, 3),
                    segments=len(lines),
                    chars=len(transcript),
                    preview=transcript[:120],
                )
                return transcript
            except Exception as e:
                logfire.error(f"Whisper transcription failed: {e}")
                raise