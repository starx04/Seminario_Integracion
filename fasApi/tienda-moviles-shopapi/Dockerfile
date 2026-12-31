FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /uvx /bin/

WORKDIR /app

# Primero las dependencias: esta capa se reutiliza mientras no cambien.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev
ENV PATH="/app/.venv/bin:$PATH"

COPY app/ ./app/
COPY alembic/ ./alembic/
COPY alembic.ini ./

# La API no necesita privilegios; solo escribe en media/.
RUN useradd --no-create-home api && mkdir media && chown api media
USER api

EXPOSE 8000

CMD ["gunicorn", "app.main:app", "-k", "uvicorn.workers.UvicornWorker", \
     "--workers", "4", "--bind", "0.0.0.0:8000", "--no-control-socket"]
