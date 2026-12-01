def test_register_creates_user(client):
    response = client.post(
        "/register",
        json={"username": "rushi", "password": "secret123"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["username"] == "rushi"
    assert "id" in body
    assert "password" not in body
    assert "hashed_password" not in body


def test_register_duplicate_username_returns_409(client):
    user = {"username": "rushi", "password": "secret123"}
    client.post("/register", json=user)
    response = client.post("/register", json=user)
    assert response.status_code == 409