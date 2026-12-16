# Preclear API on Render (SPEC-017). Build context: the repo root.
FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PLAYWRIGHT_BROWSERS_PATH=/ms-playwright PORT=7860

WORKDIR /app/api
COPY api/requirements.txt .
# libatomic1: Playwright's Chromium runner needs it; python:3.13-slim doesn't ship it
# and playwright install --with-deps misses it on this base image.
RUN apt-get update && apt-get install -y --no-install-recommends libatomic1 \
    && rm -rf /var/lib/apt/lists/*
RUN pip install -r requirements.txt && playwright install --with-deps chromium

RUN useradd -m -u 1000 user
COPY --chown=user api/app ./app
COPY --chown=user api/scripts ./scripts
COPY --chown=user api/demo ./demo
COPY --chown=user api/migrations ./migrations
COPY --chown=user api/llm_roles.yaml api/alembic.ini ./
RUN mkdir -p data/screenshots && chown -R user data
USER user

EXPOSE 7860
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips='*'"]
