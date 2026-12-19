FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 SUSHI_ENV=production SUSHI_HOST=0.0.0.0 SUSHI_PORT=8008
RUN apt-get update && apt-get install -y --no-install-recommends libglib2.0-0 libgl1 && rm -rf /var/lib/apt/lists/* && useradd --create-home --uid 10001 app
WORKDIR /app
COPY backend/requirements.txt /tmp/requirements.txt
RUN python -m pip install --upgrade pip && python -m pip install --index-url https://download.pytorch.org/whl/cpu torch torchvision && python -m pip install -r /tmp/requirements.txt --no-deps && python -m pip install fastapi uvicorn[standard] pydantic python-multipart ultralytics opencv-python-headless pillow numpy pandas scikit-learn scipy PyYAML httpx requests psutil
COPY --chown=app:app run_backend.py ./
COPY --chown=app:app backend/api ./backend/api
COPY --chown=app:app backend/machine_learning ./backend/machine_learning
COPY --chown=app:app backend/sushi_ai ./backend/sushi_ai
COPY --chown=app:app backend/data/schemas ./backend/data/schemas
COPY --chown=app:app backend/runs/sushi/E11_B_hard_negative_200/weights/best.pt ./backend/runs/sushi/E11_B_hard_negative_200/weights/best.pt
USER app
EXPOSE 8008
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8008/api/v1/health')"
CMD ["python", "-m", "uvicorn", "backend.api.main:app", "--host", "0.0.0.0", "--port", "8008"]
