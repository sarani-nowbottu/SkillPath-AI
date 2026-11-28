# ---- Build Stage ----
FROM python:3.11-slim AS builder

WORKDIR /app

# Install system dependencies for FAISS and PyTorch CPU
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libopenblas-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ---- Production Stage ----
FROM python:3.11-slim

WORKDIR /app

# Install runtime libs only
RUN apt-get update && apt-get install -y --no-install-recommends \
    libopenblas-base \
    && rm -rf /var/lib/apt/lists/*

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application source
COPY . .

# Expose Flask port
EXPOSE 5000

# Set environment defaults (can be overridden via docker-compose or -e flags)
ENV FLASK_PORT=5000 \
    FLASK_DEBUG=False \
    AI_PROVIDER=none \
    AI_API_KEY="" \
    HF_HUB_OFFLINE=1 \
    TRANSFORMERS_OFFLINE=1

# Initialize database on startup, then start Flask
CMD ["python", "-c", "import database; database.init_db(); print('DB ready.'); import os; os.system('flask run --host=0.0.0.0 --port=5000')"]
