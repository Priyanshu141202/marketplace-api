def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={"email": "alice@example.com", "password": "alicepass123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "alice@example.com"
    assert data["role"] == "customer"
    assert "hashed_password" not in data


def test_register_duplicate_email(client):
    client.post(
        "/auth/register",
        json={"email": "bob@example.com", "password": "bobpass123"},
    )
    response = client.post(
        "/auth/register",
        json={"email": "bob@example.com", "password": "differentpass"},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"


def test_login_success(client):
    client.post(
        "/auth/register",
        json={"email": "carol@example.com", "password": "carolpass123"},
    )
    response = client.post(
        "/auth/login",
        data={"username": "carol@example.com", "password": "carolpass123"},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={"email": "dave@example.com", "password": "davepass123"},
    )
    response = client.post(
        "/auth/login",
        data={"username": "dave@example.com", "password": "wrongpass"},
    )
    assert response.status_code == 401


def test_protected_route_without_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_protected_route_with_token(client):
    client.post(
        "/auth/register",
        json={"email": "erin@example.com", "password": "erinpass123"},
    )
    login_response = client.post(
        "/auth/login",
        data={"username": "erin@example.com", "password": "erinpass123"},
    )
    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["email"] == "erin@example.com"