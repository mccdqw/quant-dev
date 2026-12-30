FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir --upgrade pip

# Build context is the repository root so quant-core is available.
COPY libs/quant-core /libs/quant-core
RUN pip install --no-cache-dir -e /libs/quant-core

COPY platforms/quant-platform/backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY platforms/quant-platform/backend /app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
