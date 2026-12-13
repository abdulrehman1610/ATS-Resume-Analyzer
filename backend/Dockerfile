# ==============================================================================
# ATS Resume Analyzer — Production FastAPI Backend Container
# Optimized for CPU inference (Hugging Face Spaces / Render / Local Docker)
# ==============================================================================

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/app/.cache/huggingface \
    PRELOAD_EMBEDDING_MODEL=true \
    PORT=8000

WORKDIR /app

# Minimal OS libraries required for PyTorch/scikit-learn OpenMP and container healthcheck
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install CPU-only PyTorch first to avoid ~2 GB of unused CUDA wheels on x86_64 Linux
COPY requirements.txt ./
RUN pip install --no-cache-dir --upgrade pip \
    && if [ "$(uname -m)" = "x86_64" ]; then \
         pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch; \
       else \
         pip install --no-cache-dir torch; \
       fi \
    && pip install --no-cache-dir -r requirements.txt

# Copy backend configs, taxonomy, and application modules
COPY config ./config
COPY data/taxonomy ./data/taxonomy
COPY app ./app
COPY evaluation ./evaluation

# Pre-download default embedding model (from config/weights.yaml) into the image layer
ARG PRELOAD_MODEL=true
RUN if [ "$PRELOAD_MODEL" = "true" ]; then \
      python -c "from app.matching.semantic import preload_embedder; preload_embedder()"; \
    fi

# Load baked-in embedding model strictly from local container cache at runtime (faster cold starts)
ENV HF_HUB_OFFLINE=1 \
    TRANSFORMERS_OFFLINE=1

# Non-root runtime user with write access to Hugging Face cache if needed
RUN useradd --create-home --uid 1000 appuser \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=25s --retries=3 \
    CMD curl -f http://localhost:${PORT}/health || exit 1

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
