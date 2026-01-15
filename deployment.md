# Deployment Guide

## Prerequisites

- Docker with NVIDIA Container Toolkit
- NVIDIA GPU with Blackwell architecture (RTX 50 series) or compatible
- CUDA 12.8+ support
- ~10GB disk space for model and image

## Local Deployment

```bash
# Build base image (one-time, includes PyTorch nightly with CUDA 12.8)
make docker-base

# Build the service image (downloads model during build)
make build

# Start the service
make run

# Verify health
make test

# View logs
make logs

# Stop
make stop
```

## Kubernetes Deployment

### 1. Build and Push Image

```bash
# Build base image first
docker build -t your-registry/whisper-base:blackwell -f docker/base.Dockerfile docker/
docker push your-registry/whisper-base:blackwell

# Build service image (update FROM in Dockerfile to use registry)
docker build -t your-registry/whisper-service:latest -f docker/Dockerfile .
docker push your-registry/whisper-service:latest
```

### 2. Create ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: whisper-config
data:
  config.toml: |
    [model]
    name = "large-v3"
    device = "cuda"
    compute_type = "float16"

    [server]
    host = "0.0.0.0"
    port = 8000
    max_file_size_mb = 500

    [transcription]
    language = "auto"
    task = "transcribe"
```

### 3. Create Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: whisper-service
spec:
  replicas: 1
  selector:
    matchLabels:
      app: whisper-service
  template:
    metadata:
      labels:
        app: whisper-service
    spec:
      containers:
        - name: whisper
          image: your-registry/whisper-service:latest
          ports:
            - containerPort: 8000
          env:
            - name: WHISPER_CONFIG
              value: /app/config/config.toml
          volumeMounts:
            - name: config
              mountPath: /app/config
          resources:
            limits:
              nvidia.com/gpu: 1
              memory: "8Gi"
            requests:
              memory: "4Gi"
          livenessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 60
            periodSeconds: 30
          readinessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 30
            periodSeconds: 10
      volumes:
        - name: config
          configMap:
            name: whisper-config
```

### 4. Create Service

```yaml
apiVersion: v1
kind: Service
metadata:
  name: whisper-service
spec:
  selector:
    app: whisper-service
  ports:
    - port: 8000
      targetPort: 8000
  type: ClusterIP
```

## API Usage

```bash
# Transcribe audio file
curl -X POST -F "file=@audio.wav" http://localhost:8000/transcribe

# Response
{
  "text": "Full transcription text...",
  "language": "en",
  "language_probability": 0.98,
  "segments": [
    {"start": 0.0, "end": 2.5, "text": "First segment..."},
    {"start": 2.5, "end": 5.0, "text": "Second segment..."}
  ]
}
```

## Configuration Options

| Key | Default | Description |
|-----|---------|-------------|
| `model.name` | `large-v3` | Model: tiny, base, small, medium, large-v2, large-v3 |
| `model.device` | `cuda` | Device: cuda, cpu |
| `model.compute_type` | `float16` | Precision: float16, int8, int8_float16 |
| `server.max_file_size_mb` | `500` | Max upload size |
| `transcription.language` | `auto` | ISO language code or "auto" |
| `transcription.task` | `transcribe` | transcribe or translate |

## Troubleshooting

**CUDA out of memory**: Use smaller model or `compute_type = "int8"`

**Slow startup**: Model downloads on first run. Use pre-built image.

**Permission denied on GPU**: Ensure NVIDIA Container Toolkit is installed:
```bash
nvidia-smi  # Should show GPU
docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi
```
