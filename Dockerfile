FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HOST=0.0.0.0

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY run.py .

RUN useradd --create-home appuser && \
    mkdir -p /app/instance && \
    chown appuser:appuser /app/instance

USER appuser

EXPOSE 5000

CMD ["python", "run.py"]