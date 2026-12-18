    FROM python:3.11-slim

    ENV PYTHONUNBUFFERED=1 \
        PYTHONDONTWRITEBYTECODE=1

    WORKDIR /app/backend

    RUN apt-get update \
        && apt-get install --yes --no-install-recommends libgl1 libglib2.0-0 \
        && rm -rf /var/lib/apt/lists/*

    COPY backend/requirements.txt ./requirements.txt
    RUN python -m pip install --upgrade pip \
        && pip install --no-cache-dir -r requirements.txt

    COPY backend/ ./ 
    COPY frontend/dashboard.html /app/frontend/dashboard.html
    COPY firmware/ECS_PostAdmin_v6/INDEX_HTML.h /app/firmware/ECS_PostAdmin_v6/INDEX_HTML.h

    RUN mkdir -p /app/backend/data/evidence

    EXPOSE 8000

    HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
        CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.getenv('PORT', '8000') + '/api/health', timeout=3)" || exit 1

    CMD ["sh", "-c", "python -m uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
