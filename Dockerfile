FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends git nodejs npm bash ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /workspace
COPY . /workspace
ENV PYTHONPATH=/workspace/harness
CMD ["python", "-S", "-m", "caddy", "list", "--tasks-dir", "tasks"]
