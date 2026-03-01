# SkillGap AI - Backend (FastAPI + ML)
# Multi-stage to keep image smaller; optional stage for spaCy model download

FROM python:3.11-slim AS base

WORKDIR /app

# System deps for pdfplumber / PDF
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download spaCy model at build time (optional; can do at runtime)
RUN python -m spacy download en_core_web_sm || true

COPY . .

# Skipping local dense embedding download because we rely on Serverless Inference

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
