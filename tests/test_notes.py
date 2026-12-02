from helpers import auth_headers


def test_create_and_list_own_notes(client):
    headers = auth_headers(client, "rushi")

    create = client.post(
        "/notes",
        json={"title": "First", "content": "Hello"},
        headers=headers,
    )
    assert create.status_code == 201

    listing = client.get("/notes", headers=headers)
    assert listing.status_code == 200
    assert len(listing.json()) == 1
    assert listing.json()[0]["title"] == "First"


def test_user_cannot_read_another_users_note(client):
    rushi = auth_headers(client, "rushi")
    asha = auth_headers(client, "asha")

    create = client.post(
        "/notes",
        json={"title": "Private", "content": "Secret"},
        headers=rushi,
    )
    note_id = create.json()["id"]

    response = client.get(f"/notes/{note_id}", headers=asha)
    assert response.status_code == 404



def test_user_cannot_update_another_users_note(client):
    rushi = auth_headers(client, "rushi")
    asha = auth_headers(client, "asha")

    create = client.post(
        "/notes",
        json={"title": "Original", "content": "Keep me"},
        headers=rushi,
    )
    note_id = create.json()["id"]

    response = client.put(
        f"/notes/{note_id}",
        json={"title": "Hacked", "content": "Changed"},
        headers=asha,
    )
    assert response.status_code == 404

    check = client.get(f"/notes/{note_id}", headers=rushi)
    assert check.json()["title"] == "Original"


def test_user_cannot_delete_another_users_note(client):
    rushi = auth_headers(client, "rushi")
    asha = auth_headers(client, "asha")

    create = client.post(
        "/notes",
        json={"title": "Mine", "content": "Do not delete"},
        headers=rushi,
    )
    note_id = create.json()["id"]

    response = client.delete(f"/notes/{note_id}", headers=asha)
    assert response.status_code == 404

    check = client.get(f"/notes/{note_id}", headers=rushi)
    assert check.status_code == 200


def test_notes_routes_require_login(client):
    assert client.get("/notes").status_code == 401
    assert client.post("/notes", json={"title": "x", "content": "y"}).status_code == 401
    assert client.get("/notes/1").status_code == 401
    assert client.put("/notes/1", json={"title": "x", "content": "y"}).status_code == 401
    assert client.delete("/notes/1").status_code == 401