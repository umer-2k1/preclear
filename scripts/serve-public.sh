#!/usr/bin/env bash
# Serve the local API to the internet through a free ngrok domain (SPEC-017, D-033).
# Usage: scripts/serve-public.sh <your-name>.ngrok-free.app
# Needs: brew install ngrok, and ngrok config add-authtoken <token> (done once, by you).
# Stop with Ctrl+C. Stop `pnpm dev:api` first: both use port 8080.
set -euo pipefail
DOMAIN="${1:?usage: scripts/serve-public.sh <your-name>.ngrok-free.app}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
KEYFILE="$ROOT/.env.public"   # git ignores .env.*

if [ ! -f "$KEYFILE" ]; then
  echo "DEMO_KEY=$(openssl rand -hex 8)" > "$KEYFILE" && chmod 600 "$KEYFILE"
  echo "Made a new demo key in .env.public. Run: grep DEMO_KEY .env.public"
fi
set -a; . "$KEYFILE"; set +a
export CORS_ORIGINS="${CORS_ORIGINS:-https://preclear.umer2k1.com,https://preclear-ai.vercel.app}"

cd "$ROOT/api"
.venv/bin/uvicorn app.main:app --port 8080 --timeout-graceful-shutdown 2 &
API_PID=$!
trap 'kill $API_PID 2>/dev/null' EXIT
sleep 3
echo "API on http://localhost:8080, public at https://$DOMAIN"
ngrok http 8080 --url "https://$DOMAIN"
