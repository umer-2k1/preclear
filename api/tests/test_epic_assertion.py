import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from app.config import Settings
from app.integrations.epic import build_client_assertion


def make_settings(tmp_path):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    )
    path = tmp_path / "k.pem"
    path.write_bytes(pem)
    s = Settings(
        _env_file=None,
        database_url="postgresql://x",
        opencode_api_key="x",
        stedi_api_key="x",
        epic_client_id="client-123",
        epic_kid="kid-1",
        epic_private_key_path=path,
        epic_jwks_url="https://example.test/jwks.json",
        epic_token_url="https://epic.test/token",
        epic_fhir_base="https://epic.test/R4",
    )
    return s, key.public_key()


def test_assertion_claims_match_epic_rules(tmp_path):
    s, pub = make_settings(tmp_path)
    token = build_client_assertion(s, now=1_000_000)
    header = jwt.get_unverified_header(token)
    claims = jwt.decode(token, pub, algorithms=["RS384"], audience=s.epic_token_url,
                        options={"verify_exp": False, "verify_nbf": False, "verify_iat": False})

    assert header["alg"] == "RS384"
    assert header["kid"] == "kid-1"
    assert claims["iss"] == claims["sub"] == "client-123"
    assert claims["exp"] - claims["iat"] <= 300  # Epic rejects more than 5 minutes


def test_each_assertion_has_unique_jti(tmp_path):
    s, pub = make_settings(tmp_path)
    opts = {"verify_signature": False}
    a = jwt.decode(build_client_assertion(s), options=opts)
    b = jwt.decode(build_client_assertion(s), options=opts)
    assert a["jti"] != b["jti"]
