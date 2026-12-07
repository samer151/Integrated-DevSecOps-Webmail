import re
from app.app import app


def get_csrf_token(client):
    response = client.get("/")
    assert response.status_code == 200

    match = re.search(
        r'name="csrf_token"\s+value="([^"]+)"',
        response.get_data(as_text=True)
    )

    assert match is not None
    return match.group(1)


def test_health_endpoint():
    client = app.test_client()
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_inbox_requires_authentication():
    client = app.test_client()
    response = client.get("/inbox")

    assert response.status_code == 302


def test_login_success():
    client = app.test_client()
    csrf_token = get_csrf_token(client)

    response = client.post(
        "/",
        data={
            "username": "analyst",
            "password": "LabOnly-ChangeMe",
            "csrf_token": csrf_token
        }
    )

    assert response.status_code == 302
    assert response.location.endswith("/inbox")


def test_login_rejects_missing_csrf_token():
    client = app.test_client()

    response = client.post(
        "/",
        data={
            "username": "analyst",
            "password": "LabOnly-ChangeMe"
        }
    )

    assert response.status_code == 400
