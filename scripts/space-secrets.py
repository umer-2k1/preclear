"""Copy the API secrets from the repo-root .env into the Hugging Face Space settings (SPEC-017).

The owner runs this; values are never printed.
    ~/.hf-cli/bin/python scripts/space-secrets.py <hf-user>/<space-name> <vercel-site-url> <demo-key>
"""
import sys
from pathlib import Path

from huggingface_hub import HfApi

space, site, demo_key = sys.argv[1:4]
root = Path(__file__).resolve().parents[1]
env = {}
for line in (root / ".env").read_text().splitlines():
    if "=" in line and not line.lstrip().startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")

secrets = {k: env[k] for k in ("DATABASE_URL", "OPENCODE_API_KEY", "STEDI_API_KEY", "EPIC_CLIENT_ID", "EPIC_KID",
                                "EPIC_JWKS_URL", "EPIC_TOKEN_URL", "EPIC_FHIR_BASE") if k in env}
key_path = Path(env.get("EPIC_PRIVATE_KEY_PATH", "")).expanduser()
if key_path.is_file():
    secrets["EPIC_PRIVATE_KEY"] = key_path.read_text()
secrets["DEMO_KEY"] = demo_key

variables = {
    "CORS_ORIGINS": site.rstrip("/"),
    "PORTAL_BASE_URL": "http://localhost:7860/portal",
    "PAS_BASE_URL": "http://localhost:7860/mock/pas",
}
for k in ("OPENCODE_BASE_URL", "HAPI_FHIR_BASE"):
    if k in env:
        variables[k] = env[k]

api = HfApi()
for k, v in secrets.items():
    api.add_space_secret(space, k, v)
for k, v in variables.items():
    api.add_space_variable(space, k, v)
print(f"set {len(secrets)} secrets: {', '.join(sorted(secrets))}")
print(f"set {len(variables)} variables: {', '.join(sorted(variables))}")
