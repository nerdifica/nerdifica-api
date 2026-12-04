from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)
URL = "/api/v1/financas/juros-compostos"


def test_valid_request() -> None:
    response = client.post(URL, json={"principal": 1000, "rate": 1, "periods": 12})
    assert response.status_code == 200
    assert response.json() == {"result": 1126.83, "interest_earned": 126.83}


def test_out_of_range_inputs_are_rejected_not_500() -> None:
    for body in (
        {"principal": 1, "rate": 100, "periods": 100000},
        {"principal": 1e300, "rate": 1000, "periods": 1200},
        {"principal": 1, "rate": 1, "periods": 1, "extra": "x"},
    ):
        assert client.post(URL, json=body).status_code == 422


def test_overflow_within_bounds_returns_422() -> None:
    response = client.post(URL, json={"principal": 1e12, "rate": 1000, "periods": 1200})
    assert response.status_code == 422
    assert response.json() == {"detail": "Resultado grande demais para ser calculado"}


def test_docs_disabled_by_default() -> None:
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code == 404


def test_cors_only_allows_post() -> None:
    response = client.options(
        URL,
        headers={"Origin": "http://localhost:3000", "Access-Control-Request-Method": "DELETE"},
    )
    assert response.status_code == 400
