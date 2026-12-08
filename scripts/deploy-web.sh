#!/usr/bin/env bash
# Build the website and deploy it to Vercel as static files (SPEC-017).
# Usage: scripts/deploy-web.sh <api-url> [site-url]
# Needs: npx vercel login (done once).
set -euo pipefail
API="${1:?usage: scripts/deploy-web.sh <api-url> [site-url]}"
SITE="${2:-}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$(mktemp -d)/preclear-ai"   # the folder name becomes the Vercel project name

cd "$ROOT/apps/web"
VITE_API_BASE="$API" SITE_URL="$SITE" pnpm build
mkdir -p "$OUT" && cp -R dist/. "$OUT/" && cp vercel.json "$OUT/"
[ -d "$ROOT/apps/web/.vercel" ] && cp -R "$ROOT/apps/web/.vercel" "$OUT/"
cd "$OUT" && npx --yes vercel@latest deploy --prod --yes
# Keep the project link so the next deploy goes to the same project.
mkdir -p "$ROOT/apps/web/.vercel" && cp -R "$OUT/.vercel/." "$ROOT/apps/web/.vercel/"
