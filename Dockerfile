# Image de production pour l'API FastAPI (V0 pre-MVP).
# Base slim pour limiter la taille ; Python 3.12 (aligne sur le code).
FROM python:3.12-slim

# Bonnes pratiques runtime Python en conteneur.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 1) Dependances d'abord pour profiter du cache de couches Docker.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# 2) Code applicatif et frontend statique.
COPY app ./app
COPY frontend ./frontend

EXPOSE 8000

# Sonde de sante alignee sur l'endpoint /health.
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0) if urllib.request.urlopen('http://localhost:8000/health').status==200 else sys.exit(1)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
