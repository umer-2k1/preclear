# Preclear API on a Hugging Face Docker Space (SPEC-017). Built from the folder scripts/deploy-space.sh makes.
FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

WORKDIR /app/api
COPY api/requirements.txt .
RUN pip install -r requirements.txt && playwright install --with-deps chromium

# Spaces run the container as user 1000.
RUN useradd -m -u 1000 user
COPY --chown=user api/ /app/api/
RUN mkdir -p /app/api/data/screenshots && chown -R user /app/api/data
USER user

EXPOSE 7860
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860", "--proxy-headers"]
