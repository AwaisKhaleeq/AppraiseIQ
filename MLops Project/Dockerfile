# ── Stage 1: Base image ──────────────────────────────────────────────────────
FROM python:3.11-slim

# Set working directory inside the container
WORKDIR /app

# ── System dependencies ───────────────────────────────────────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# ── Copy and install Python dependencies first (for layer caching) ────────────
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt

# ── Copy all project source code ──────────────────────────────────────────────
COPY . .

# ── Expose the FastAPI port ───────────────────────────────────────────────────
EXPOSE 8000

# ── Default command: run the FastAPI server ───────────────────────────────────
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
