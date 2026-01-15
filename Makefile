.PHONY: docker-base build run stop logs test clean lint

IMAGE_NAME := whisper-service
CONTAINER_NAME := whisper-service

docker-base:
	docker build -t whisper-base:blackwell -f docker/base.Dockerfile docker/

build: docker-base
	docker compose -f docker/docker-compose.yml build

run:
	docker compose -f docker/docker-compose.yml up -d

stop:
	docker compose -f docker/docker-compose.yml down

logs:
	docker compose -f docker/docker-compose.yml logs -f

test:
	@echo "Testing health endpoint..."
	curl -s http://localhost:8000/health | python3 -m json.tool
	@echo "\nService is running. Use: curl -X POST -F 'file=@audio.wav' http://localhost:8000/transcribe"

clean:
	docker compose -f docker/docker-compose.yml down -v --rmi local

lint:
	uv run ruff check src/
	uv run ruff format --check src/
	uv run mypy src/

format:
	uv run ruff check --fix src/
	uv run ruff format src/
