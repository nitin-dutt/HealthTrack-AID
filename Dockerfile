FROM python:3.11-slim

LABEL project=healthtrack
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HF_HOME=/srv/hf
WORKDIR /srv

COPY requirements.txt requirements-hf.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Hugging Face matching, on by default (CPU-only PyTorch). For a small image: --build-arg HF=0
ARG HF=1
RUN if [ "$HF" = "1" ]; then \
      pip install --no-cache-dir torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu && \
      pip install --no-cache-dir sentence-transformers==6.3.0; \
    fi

# Only what the running app needs: code, the symptom vocabulary and the trained model.
COPY app ./app
COPY data/mappings ./data/mappings
COPY models ./models

# Fetch the embedding model at build time, so the running container never calls out.
RUN if [ "$HF" = "1" ]; then python -c "from app.services.semantic import load_encoder; load_encoder(local_only=False)"; fi
ENV HEALTHTRACK_HF=$HF HF_HUB_OFFLINE=1

RUN useradd --system --no-create-home appuser
USER appuser

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
