"""Tests e2e del flujo de autenticación JWT.

Cubren:
- POST /auth/token con credenciales válidas -> 200 + token
- POST /auth/token con credenciales inválidas -> 401
- GET /orders/ sin token -> 401
- GET /orders/ con token -> 200
"""

from fastapi.testclient import TestClient
from rickmorty_orders.infrastructure.api_app import app

client = TestClient(app)


# ============================================
# POST /auth/token
# ============================================


def test_login_credenciales_validas_devuelve_token() -> None:
    response = client.post(
        "/auth/token",
        data={"username": "demo", "password": "demo123"},
    )
    assert response.status_code == 200
    body = response.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str)


def test_login_usuario_inexistente_devuelve_401() -> None:
    response = client.post(
        "/auth/token",
        data={"username": "noexiste", "password": "x"},
    )
    assert response.status_code == 401


def test_login_password_incorrecta_devuelve_401() -> None:
    response = client.post(
        "/auth/token",
        data={"username": "demo", "password": "mala"},
    )
    assert response.status_code == 401


# ============================================
# GET /orders/ (protegido)
# ============================================


def test_orders_sin_token_devuelve_401() -> None:
    response = client.get("/orders/")
    assert response.status_code == 401
    assert response.headers.get("www-authenticate") == "Bearer"


def test_orders_con_token_valido_devuelve_200() -> None:
    login = client.post(
        "/auth/token",
        data={"username": "demo", "password": "demo123"},
    )
    token = login.json()["access_token"]
    response = client.get(
        "/orders/",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200


def test_orders_con_token_invalido_devuelve_401() -> None:
    response = client.get(
        "/orders/",
        headers={"Authorization": "Bearer token.falso.aqui"},
    )
    assert response.status_code == 401


# ============================================
# POST /orders/ (protegido)
# ============================================


def test_post_orders_sin_token_devuelve_401() -> None:
    response = client.post(
        "/orders/",
        json={
            "customer_email": "demo@example.com",
            "items": [{"character_id": 1, "quantity": 1}],
        },
    )
    assert response.status_code == 401
