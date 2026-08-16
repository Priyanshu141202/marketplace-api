def register_and_login(client, email, password):
    client.post("/auth/register", json={"email": email, "password": password})
    response = client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )
    return response.json()["access_token"]


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def create_product(client, seller_token, name="Test Product", price=10.00, stock=20):
    response = client.post(
        "/products/",
        json={"name": name, "description": "A product", "price": price, "stock": stock},
        headers=auth_headers(seller_token),
    )
    return response.json()["id"]


def test_create_order_success(client):
    seller_token = register_and_login(client, "orderseller1@example.com", "pass12345")
    product_id = create_product(client, seller_token, price=10.00, stock=20)

    buyer_token = register_and_login(client, "orderbuyer1@example.com", "pass12345")
    response = client.post(
        "/orders/",
        json={"product_id": product_id, "quantity": 3},
        headers=auth_headers(buyer_token),
    )

    assert response.status_code == 201
    data = response.json()
    assert data["quantity"] == 3
    assert data["total_price"] == "30.00"
    assert data["status"] == "pending"


def test_create_order_requires_auth(client):
    seller_token = register_and_login(client, "orderseller2@example.com", "pass12345")
    product_id = create_product(client, seller_token)

    response = client.post(
        "/orders/",
        json={"product_id": product_id, "quantity": 1},
    )
    assert response.status_code == 401


def test_create_order_reduces_stock(client):
    seller_token = register_and_login(client, "orderseller3@example.com", "pass12345")
    product_id = create_product(client, seller_token, stock=20)

    buyer_token = register_and_login(client, "orderbuyer3@example.com", "pass12345")
    client.post(
        "/orders/",
        json={"product_id": product_id, "quantity": 5},
        headers=auth_headers(buyer_token),
    )

    product_response = client.get(f"/products/{product_id}")
    assert product_response.json()["stock"] == 15


def test_create_order_insufficient_stock(client):
    seller_token = register_and_login(client, "orderseller4@example.com", "pass12345")
    product_id = create_product(client, seller_token, stock=5)

    buyer_token = register_and_login(client, "orderbuyer4@example.com", "pass12345")
    response = client.post(
        "/orders/",
        json={"product_id": product_id, "quantity": 100},
        headers=auth_headers(buyer_token),
    )

    assert response.status_code == 400

    # Confirm stock was NOT touched by the failed order
    product_response = client.get(f"/products/{product_id}")
    assert product_response.json()["stock"] == 5


def test_create_order_nonexistent_product(client):
    buyer_token = register_and_login(client, "orderbuyer5@example.com", "pass12345")
    response = client.post(
        "/orders/",
        json={"product_id": 9999, "quantity": 1},
        headers=auth_headers(buyer_token),
    )
    assert response.status_code == 404


def test_create_order_rejects_zero_quantity(client):
    seller_token = register_and_login(client, "orderseller6@example.com", "pass12345")
    product_id = create_product(client, seller_token)

    buyer_token = register_and_login(client, "orderbuyer6@example.com", "pass12345")
    response = client.post(
        "/orders/",
        json={"product_id": product_id, "quantity": 0},
        headers=auth_headers(buyer_token),
    )
    assert response.status_code == 422


def test_list_my_orders_returns_only_own_orders(client):
    seller_token = register_and_login(client, "orderseller7@example.com", "pass12345")
    product_id = create_product(client, seller_token)

    buyer1_token = register_and_login(client, "orderbuyer7a@example.com", "pass12345")
    buyer2_token = register_and_login(client, "orderbuyer7b@example.com", "pass12345")

    client.post(
        "/orders/",
        json={"product_id": product_id, "quantity": 2},
        headers=auth_headers(buyer1_token),
    )
    client.post(
        "/orders/",
        json={"product_id": product_id, "quantity": 3},
        headers=auth_headers(buyer2_token),
    )

    response = client.get("/orders/me", headers=auth_headers(buyer1_token))
    assert response.status_code == 200
    orders = response.json()
    assert len(orders) == 1
    assert orders[0]["quantity"] == 2


def test_list_my_orders_empty_when_none_placed(client):
    token = register_and_login(client, "orderbuyer8@example.com", "pass12345")
    response = client.get("/orders/me", headers=auth_headers(token))
    assert response.status_code == 200
    assert response.json() == []


def test_list_my_orders_requires_auth(client):
    response = client.get("/orders/me")
    assert response.status_code == 401