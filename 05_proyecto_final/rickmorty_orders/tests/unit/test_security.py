"""Tests unitarios de la capa de seguridad (hash + JWT)."""

import pytest
from fastapi import HTTPException
from rickmorty_orders.infrastructure.security import (
    create_access_token,
    decode_token,
    hash_password,
    verify_password,
)

# ============================================
# hash_password / verify_password
# ============================================


def test_hash_password_devuelve_hash_distinto_al_plain() -> None:
    """El hash nunca debe ser igual a la contraseña en texto plano."""
    plain = "mi_password_segura"
    hashed = hash_password(plain)
    assert hashed != plain
    assert hashed.startswith("$2b$")  # bcrypt prefix


def test_hash_password_es_no_deterministico() -> None:
    """Dos hashes de la misma contraseña deben ser distintos (salt aleatorio)."""
    plain = "mi_password_segura"
    assert hash_password(plain) != hash_password(plain)


def test_verify_password_correcta() -> None:
    plain = "demo123"
    hashed = hash_password(plain)
    assert verify_password(plain, hashed) is True


def test_verify_password_incorrecta() -> None:
    hashed = hash_password("demo123")
    assert verify_password("otra_cosa", hashed) is False


# ============================================
# create_access_token / decode_token
# ============================================


def test_create_access_token_devuelve_string() -> None:
    token = create_access_token("demo")
    assert isinstance(token, str)
    assert token.count(".") == 2  # JWT tiene 3 partes


def test_decode_token_devuelve_subject() -> None:
    token = create_access_token("demo")
    assert decode_token(token) == "demo"


def test_decode_token_firma_invalida_lanza_401() -> None:
    token = create_access_token("demo")
    # Modificamos el último carácter de la firma
    tampered = token[:-1] + ("A" if token[-1] != "A" else "B")
    with pytest.raises(HTTPException) as exc_info:
        decode_token(tampered)
    assert exc_info.value.status_code == 401


def test_decode_token_basura_lanza_401() -> None:
    with pytest.raises(HTTPException) as exc_info:
        decode_token("esto.no.es.un.jwt")
    assert exc_info.value.status_code == 401


def test_decode_token_expirado_lanza_401() -> None:
    """Token con expiración negativa debe considerarse expirado."""
    token = create_access_token("demo", expires_minutes=-1)
    with pytest.raises(HTTPException) as exc_info:
        decode_token(token)
    assert exc_info.value.status_code == 401
    assert "expirado" in exc_info.value.detail.lower()
