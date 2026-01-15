"""Whisper transcription wrapper."""

from dataclasses import dataclass
from pathlib import Path

from faster_whisper import WhisperModel

from .config import Config


@dataclass
class Segment:
    start: float
    end: float
    text: str


@dataclass
class TranscriptionResult:
    text: str
    language: str
    language_probability: float
    segments: list[Segment]


class Transcriber:
    """Wrapper around faster-whisper model."""

    def __init__(self, config: Config) -> None:
        self._config = config
        self._model = WhisperModel(
            config.model.name,
            device=config.model.device,
            compute_type=config.model.compute_type,
        )

    def transcribe(self, audio_path: Path) -> TranscriptionResult:
        """Transcribe audio file to text."""
        segments_iter, info = self._model.transcribe(
            str(audio_path),
            language=self._config.transcription.language,
            task=self._config.transcription.task,
            vad_filter=True,
        )

        segments = [
            Segment(start=s.start, end=s.end, text=s.text.strip())
            for s in segments_iter
        ]

        full_text = " ".join(s.text for s in segments)

        return TranscriptionResult(
            text=full_text,
            language=info.language,
            language_probability=info.language_probability,
            segments=segments,
        )
