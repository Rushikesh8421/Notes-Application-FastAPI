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


def test_login_returns_token_that_works_on_me(client):
    client.post("/register", json={"username": "rushi", "password": "secret123"})

    response = client.post(
        "/login",
        data={"username": "rushi", "password": "secret123"},
    )
    assert response.status_code == 200
    token = response.json()["access_token"]

    me_response = client.get("/me", headers={"Authorization": f"Bearer {token}"})
    assert me_response.status_code == 200
    assert me_response.json()["username"] == "rushi"



def test_login_wrong_password_returns_401(client):
    client.post("/register", json={"username": "rushi", "password": "secret123"})

    response = client.post(
        "/login",
        data={"username": "rushi", "password": "wrongpassword"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"


def test_login_unknown_username_returns_401(client):
    response = client.post(
        "/login",
        data={"username": "nobody", "password": "secret123"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"