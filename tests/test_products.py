def register_and_login(client, email, password):
    client.post("/auth/register", json={"email": email, "password": password})
    response = client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )
    return response.json()["access_token"]


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_create_product(client):
    token = register_and_login(client, "seller1@example.com", "pass12345")
    response = client.post(
        "/products/",
        json={"name": "Keyboard", "description": "Mechanical keyboard", "price": 49.99, "stock": 10},
        headers=auth_headers(token),
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Keyboard"
    assert data["stock"] == 10
    assert "owner_id" in data


def test_create_product_requires_auth(client):
    response = client.post(
        "/products/",
        json={"name": "Monitor", "price": 199.99, "stock": 5},
    )
    assert response.status_code == 401


def test_create_product_rejects_negative_price(client):
    token = register_and_login(client, "seller2@example.com", "pass12345")
    response = client.post(
        "/products/",
        json={"name": "Bad Product", "price": -5, "stock": 5},
        headers=auth_headers(token),
    )
    assert response.status_code == 422


def test_list_products_no_auth_needed(client):
    token = register_and_login(client, "seller3@example.com", "pass12345")
    client.post(
        "/products/",
        json={"name": "Webcam", "price": 29.99, "stock": 20},
        headers=auth_headers(token),
    )
    response = client.get("/products/")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_single_product(client):
    token = register_and_login(client, "seller4@example.com", "pass12345")
    create_response = client.post(
        "/products/",
        json={"name": "Headset", "price": 59.99, "stock": 15},
        headers=auth_headers(token),
    )
    product_id = create_response.json()["id"]

    response = client.get(f"/products/{product_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Headset"


def test_get_nonexistent_product(client):
    response = client.get("/products/9999")
    assert response.status_code == 404


def test_owner_can_update_product(client):
    token = register_and_login(client, "seller5@example.com", "pass12345")
    create_response = client.post(
        "/products/",
        json={"name": "Mouse Pad", "price": 9.99, "stock": 100},
        headers=auth_headers(token),
    )
    product_id = create_response.json()["id"]

    response = client.put(
        f"/products/{product_id}",
        json={"stock": 80},
        headers=auth_headers(token),
    )
    assert response.status_code == 200
    data = response.json()
    assert data["stock"] == 80
    assert data["name"] == "Mouse Pad"  # untouched field stays the same


def test_non_owner_cannot_update_product(client):
    owner_token = register_and_login(client, "seller6@example.com", "pass12345")
    create_response = client.post(
        "/products/",
        json={"name": "Speaker", "price": 39.99, "stock": 25},
        headers=auth_headers(owner_token),
    )
    product_id = create_response.json()["id"]

    other_token = register_and_login(client, "randomuser@example.com", "pass12345")
    response = client.put(
        f"/products/{product_id}",
        json={"stock": 999},
        headers=auth_headers(other_token),
    )
    assert response.status_code == 403


def test_owner_can_delete_product(client):
    token = register_and_login(client, "seller7@example.com", "pass12345")
    create_response = client.post(
        "/products/",
        json={"name": "Charger", "price": 15.99, "stock": 30},
        headers=auth_headers(token),
    )
    product_id = create_response.json()["id"]

    response = client.delete(f"/products/{product_id}", headers=auth_headers(token))
    assert response.status_code == 204

    get_response = client.get(f"/products/{product_id}")
    assert get_response.status_code == 404


def test_non_owner_cannot_delete_product(client):
    owner_token = register_and_login(client, "seller8@example.com", "pass12345")
    create_response = client.post(
        "/products/",
        json={"name": "Cable", "price": 5.99, "stock": 50},
        headers=auth_headers(owner_token),
    )
    product_id = create_response.json()["id"]

    other_token = register_and_login(client, "randomuser2@example.com", "pass12345")
    response = client.delete(f"/products/{product_id}", headers=auth_headers(other_token))
    assert response.status_code == 403