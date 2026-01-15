# Whisper service for Blackwell GPUs (RTX 50 series)
# Requires: make docker-base first

FROM whisper-base:blackwell

COPY pyproject.toml .
COPY src/ src/
RUN uv pip install .

# Download model at build time for faster startup
ARG MODEL_NAME=large-v3
RUN python -c "from faster_whisper import WhisperModel; WhisperModel('${MODEL_NAME}', device='cpu', compute_type='int8')"

COPY config/ config/

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "whisper_service.api:app", "--host", "0.0.0.0", "--port", "8000"]
