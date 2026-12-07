from app.app import app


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

    response = client.post(
        "/",
        data={
            "username": "analyst",
            "password": "LabOnly-ChangeMe"
        }
    )

    assert response.status_code == 302
    assert response.location.endswith("/inbox")
