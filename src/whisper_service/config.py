"""Configuration loader from TOML."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import tomllib


@dataclass(frozen=True)
class ModelConfig:
    name: str
    device: Literal["cuda", "cpu"]
    compute_type: str


@dataclass(frozen=True)
class ServerConfig:
    host: str
    port: int
    max_file_size_mb: int


@dataclass(frozen=True)
class TranscriptionConfig:
    language: str | None
    task: Literal["transcribe", "translate"]


@dataclass(frozen=True)
class Config:
    model: ModelConfig
    server: ServerConfig
    transcription: TranscriptionConfig


def load_config(path: Path | None = None) -> Config:
    """Load configuration from TOML file."""
    if path is None:
        path = Path(os.getenv("WHISPER_CONFIG", "/app/config/config.toml"))

    with open(path, "rb") as f:
        data = tomllib.load(f)

    model = data.get("model", {})
    server = data.get("server", {})
    transcription = data.get("transcription", {})

    lang = transcription.get("language", "auto")
    if lang == "auto":
        lang = None

    return Config(
        model=ModelConfig(
            name=model.get("name", "large-v3"),
            device=model.get("device", "cuda"),
            compute_type=model.get("compute_type", "float16"),
        ),
        server=ServerConfig(
            host=server.get("host", "0.0.0.0"),
            port=server.get("port", 8000),
            max_file_size_mb=server.get("max_file_size_mb", 500),
        ),
        transcription=TranscriptionConfig(
            language=lang,
            task=transcription.get("task", "transcribe"),
        ),
    )
