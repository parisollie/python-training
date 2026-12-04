"""Seguridad de la capa de infraestructura: hashing + JWT.

Vive en infrastructure porque la seguridad es un adaptador de entrada
(FastAPI). El dominio no conoce nada de tokens ni contraseñas.
"""

from datetime import UTC, datetime, timedelta
from typing import Annotated

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from rickmorty_orders.infrastructure.config import get_settings

# Esquema OAuth2: busca "Authorization: Bearer <token>".
# tokenUrl es solo para Swagger UI (botón Authorize).
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    """Devuelve el hash bcrypt de una contraseña en texto plano."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Compara una contraseña con su hash bcrypt."""
    return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())


def create_access_token(subject: str, expires_minutes: int = 30) -> str:
    """Crea un JWT firmado con la SECRET_KEY del proyecto."""
    settings = get_settings()
    expire = datetime.now(UTC) + timedelta(minutes=expires_minutes)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def decode_token(token: str) -> str:
    """Valida el JWT y devuelve el 'sub' (username). Lanza 401 si es inválido."""
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expirado",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    except jwt.InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    sub = payload.get("sub")
    if not sub:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token sin subject",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return str(sub)


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> str:
    """Dependencia de FastAPI: devuelve el username del JWT válido."""
    return decode_token(token)
