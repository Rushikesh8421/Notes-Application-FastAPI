def auth_headers(client, username):
    client.post("/register", json={"username": username, "password": "secret123"})
    response = client.post(
        "/login",
        data={"username": username, "password": "secret123"},
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}