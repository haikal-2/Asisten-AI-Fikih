# Stage 1: Build Flagship React + Vite + Tailwind Frontend
FROM node:22-slim AS frontend-builder

WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund

COPY frontend/ ./
ENV VITE_API_BASE_URL=""
RUN npm run build

# Stage 2: Lean Python 3.12 Runtime (Hugging Face Spaces / Free Docker Host, Port 7860)
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HUB_DISABLE_XET=1 \
    VECTOR_BACKEND=chroma \
    EMBEDDING_MODEL=intfloat/multilingual-e5-small \
    GEMINI_MODEL=gemini-3.5-flash-lite \
    PORT=7860

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Non-root UID 1000 required by Hugging Face Spaces and container security best practices
RUN useradd -m -u 1000 user
USER user

ENV HOME=/home/user \
    PATH="/home/user/.local/bin:${PATH}" \
    HF_HOME=/home/user/.cache/huggingface \
    SENTENCE_TRANSFORMERS_HOME=/home/user/.cache/sentence-transformers

WORKDIR /home/user/app

# Install CPU-only PyTorch first to avoid downloading multi-GB CUDA wheels on CPU hosts
RUN pip install --no-cache-dir --user \
    torch --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir --user \
    "fastapi>=0.115.0" \
    "uvicorn[standard]>=0.30.0" \
    "pydantic>=2.9.0" \
    "python-dotenv>=1.0.1" \
    "httpx>=0.27.0" \
    "chromadb>=0.5.15" \
    "rank-bm25>=0.2.2" \
    "sentence-transformers>=3.1.0" \
    "numpy>=1.26.0" \
    "google-genai>=0.5.0"

COPY --chown=user:user src/ ./src/
COPY --chown=user:user data/processed/corpus_fikih.json ./data/processed/corpus_fikih.json
COPY --chown=user:user --from=frontend-builder /build/frontend/dist ./frontend/dist

RUN mkdir -p data/chroma_db data/hitl_logs && echo "[]" > data/hitl_logs/hitl_queue.json

EXPOSE 7860

HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=3 \
    CMD curl -f http://127.0.0.1:7860/health || exit 1

CMD ["sh", "-c", "uvicorn src.api.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
