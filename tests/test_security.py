import pytest
from fastapi.testclient import TestClient

from app.db import init_db
from app.main import app


@pytest.fixture(scope="module")
def client():
    init_db()
    with TestClient(app) as test_client:
        yield test_client


def test_mass_assignment_is_blocked(client: TestClient):
    response = client.put(
        "/profile/1",
        headers={"X-User-Id": "1"},
        json={"role": "admin"},
    )

    assert response.status_code == 200
    assert response.json()["role"] != "admin"


def test_idor_is_blocked(client: TestClient):
    response = client.get("/invoice/2", headers={"X-User-Id": "1"})
    assert response.status_code in {403, 404}
