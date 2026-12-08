# Backend image (D1): one Python project, two targets — `api` (Uvicorn) and `worker` (Celery).
# Build context: services/backend. Images by tag and digest (docs/TECH_DECISIONS.md §1.3).
FROM python:3.14.10-slim-trixie@sha256:22eafb370920ad8b429e0aec3fff433e0669968519f5d60469d83729c138b28b AS base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

FROM base AS build
# uv 0.13.10 (approved tooling pin) installs exactly what uv.lock records; it is not copied into the runtime image.
RUN pip install --no-cache-dir --disable-pip-version-check uv==0.13.10
WORKDIR /app
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_PYTHON_DOWNLOADS=never \
    UV_PYTHON=/usr/local/bin/python3.14 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

FROM base AS runtime
RUN groupadd --system --gid 10001 eeip && useradd --system --uid 10001 --gid eeip --no-create-home eeip
COPY --from=build /opt/venv /opt/venv
WORKDIR /app
COPY alembic.ini ./
COPY alembic ./alembic
COPY src ./src
ENV PATH=/opt/venv/bin:$PATH \
    PYTHONPATH=/app/src
USER 10001:10001

FROM runtime AS api
EXPOSE 8000
# --proxy-headers: forwarded headers are honoured only from FORWARDED_ALLOW_IPS, set by Compose to exactly the
# Next.js container's fixed internal address (D32-A1). Access log off: application logs are structured JSON.
CMD ["uvicorn", "--factory", "eeip.main:create_app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--no-access-log", "--no-server-header"]

FROM runtime AS worker
CMD ["celery", "-A", "eeip.worker", "worker", "--pool=prefork", "--concurrency=2", "--loglevel=INFO", "--hostname=worker@%h"]
