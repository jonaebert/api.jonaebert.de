# Production-Image für api.jonaebert.de (FastAPI). Enthält bewusst keine Variablenwerte.
# Wird von GitHub Actions gebaut (.github/workflows/docker-image.yml) und von Coolify nur noch gepullt.

FROM python:3.15-slim

WORKDIR /code

COPY ./requirements.txt /code/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

COPY ./app /code/app

# Für Healthchecks (curl)
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /code
USER appuser

CMD ["uvicorn", "app.main:app", "--proxy-headers", "--host", "0.0.0.0", "--port", "8000"]
