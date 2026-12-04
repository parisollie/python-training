"""Router de autenticación: POST /auth/token.

Usuario de prueba en memoria (para demo). En producción, esto iría
contra una tabla `users` en la DB con hash bcrypt.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from rickmorty_orders.infrastructure.security import (
    create_access_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])

# Usuario de demo: username "demo", password "demo123"
_FAKE_USERS_DB: dict[str, dict[str, str]] = {
    "demo": {
        "username": "demo",
        "hashed_password": hash_password("demo123"),
    },
}


@router.post("/token")
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> dict[str, str]:
    """Valida usuario/contraseña y devuelve un JWT."""
    user = _FAKE_USERS_DB.get(form_data.username)
    if user is None or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(subject=user["username"])
    return {"access_token": token, "token_type": "bearer"}
