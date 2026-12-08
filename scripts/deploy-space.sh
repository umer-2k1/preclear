#!/usr/bin/env bash
# Upload the API to a Hugging Face Docker Space (SPEC-017).
# Usage: scripts/deploy-space.sh <hf-user>/<space-name>
# Needs: hf auth login (done once). Secrets are set separately with scripts/space-secrets.py.
set -euo pipefail
SPACE="${1:?usage: scripts/deploy-space.sh <hf-user>/<space-name>}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT

cp "$ROOT/deploy/space/Dockerfile" "$ROOT/deploy/space/README.md" "$OUT/"
mkdir -p "$OUT/api"
rsync -a --exclude '__pycache__' --exclude '*.pyc' \
  "$ROOT/api/app" "$ROOT/api/scripts" "$ROOT/api/demo" "$ROOT/api/migrations" \
  "$ROOT/api/requirements.txt" "$ROOT/api/llm_roles.yaml" "$ROOT/api/alembic.ini" "$OUT/api/"

"${HF_PYTHON:-$HOME/.hf-cli/bin/python}" - "$SPACE" "$OUT" <<'PY'
import sys
from huggingface_hub import HfApi
space, folder = sys.argv[1], sys.argv[2]
api = HfApi()
api.create_repo(space, repo_type="space", space_sdk="docker", exist_ok=True)
api.upload_folder(repo_id=space, repo_type="space", folder_path=folder,
                  commit_message="Deploy Preclear API", delete_patterns=["api/**"])
print(f"uploaded. Build log: https://huggingface.co/spaces/{space}?logs=build")
PY
