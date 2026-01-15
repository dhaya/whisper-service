"""FastAPI application for whisper transcription service."""

import tempfile
from contextlib import asynccontextmanager
from dataclasses import asdict
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile

from .config import load_config
from .transcriber import Transcriber

ALLOWED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".flac", ".ogg", ".webm", ".mp4"}

transcriber: Transcriber | None = None
config = load_config()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load model on startup."""
    global transcriber
    transcriber = Transcriber(config)
    yield
    transcriber = None


app = FastAPI(
    title="Whisper Transcription Service",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}


@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...)) -> dict[str, Any]:
    """Transcribe uploaded audio file."""
    if transcriber is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    if file.filename is None:
        raise HTTPException(status_code=400, detail="Filename required")

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    content = await file.read()
    max_bytes = config.server.max_file_size_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Max: {config.server.max_file_size_mb}MB",
        )

    with tempfile.NamedTemporaryFile(suffix=ext, delete=True) as tmp:
        tmp.write(content)
        tmp.flush()
        result = transcriber.transcribe(Path(tmp.name))

    return asdict(result)
