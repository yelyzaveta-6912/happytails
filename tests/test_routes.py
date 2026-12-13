import pytest


@pytest.mark.parametrize("endpoint", ["/", "/health"]) # Перевірка основних маршрутів
def test_public_routes(client, endpoint):
    response = client.get(endpoint)

    assert response.status_code == 200
    assert response.is_json


# GET
@pytest.mark.parametrize("endpoint,status", [
    ("/items", 200),
    ("/items/1", 200),
    ("/items/999", 404),
])
def test_get_items(client, admin_auth, endpoint, status):
    response = client.get(endpoint, auth=admin_auth)

    assert response.status_code == status
    assert response.is_json


# POST
def test_add_item(client, admin_auth, valid_item):
    response = client.post(
        "/items", json=valid_item, auth=admin_auth
    )

    assert response.status_code == 201
    assert response.json["item"]["name"] == valid_item["name"]


# PUT
def test_update_item(client, admin_auth, valid_item):
    valid_item["price"] = 10.99

    response = client.put(
        "/items/1", json=valid_item, auth=admin_auth
    )

    assert response.status_code == 200
    assert response.json["item"]["price"] == 10.99


# DELETE
def test_delete_item(client, admin_auth):
    response = client.delete("/items/1", auth=admin_auth)

    assert response.status_code == 200
    assert client.get(
        "/items/1", auth=admin_auth
    ).status_code == 404


def test_replace_catalog(client, admin_auth, valid_item): # Перевірка заміни каталогу
    response = client.put(
        "/items", json=[valid_item], auth=admin_auth
    )

    assert response.status_code == 200
    assert response.json["total_items"] == 1

    catalog = client.get("/items", auth=admin_auth).json

    assert len(catalog) == 1
    assert catalog[0]["name"] == valid_item["name"]


def test_delete_catalog(client, admin_auth): # Перевірка очищення каталогу
    response = client.delete("/items", auth=admin_auth)

    assert response.status_code == 200
    assert client.get(
        "/items", auth=admin_auth
    ).json == []


@pytest.mark.parametrize("method", ["PUT", "DELETE"]) # Перевірка неіснуючих товарів
def test_item_not_found(client, admin_auth, valid_item, method):
    response = client.open(
        "/items/999",
        method=method,
        json=valid_item,
        auth=admin_auth
    )

    assert response.status_code == 404


@pytest.mark.parametrize("field,value", [ # Перевірка валідації даних
    ("name", ""),
    ("price", -10),
    ("price", "invalid"),
    ("stock", -1),
    ("stock", "invalid"),
    ("image_url", 123),
])
def test_invalid_item(client, admin_auth, valid_item, field, value):
    valid_item[field] = value

    response = client.post(
        "/items", json=valid_item, auth=admin_auth
    )

    assert response.status_code == 400


def test_missing_field(client, admin_auth, valid_item):
    del valid_item["name"]

    response = client.post(
        "/items", json=valid_item, auth=admin_auth
    )

    assert response.status_code == 400


@pytest.mark.parametrize("data", [{}, [], [{}]]) # Перевірка некоректного каталогу
def test_invalid_catalog(client, admin_auth, data):
    before = client.get("/items", auth=admin_auth).json
    assert len(before) > 0

    response = client.put("/items", json=data, auth=admin_auth)

    assert response.status_code == 400

    after = client.get("/items", auth=admin_auth).json
    assert after == before


# Перевірка статистичних показників
def test_stats_empty(client):
    response = client.get("/api/stats")

    assert response.status_code == 400
    assert response.json["error"] == "No values provided"


def test_stats_single_value(client):
    response = client.get("/api/stats?v=5")

    assert response.status_code == 200
    assert response.json == {
        "count": 1,
        "mean": 5.0,
        "min": 5.0,
        "max": 5.0,
        "variance": 0.0,
        "median": 5.0,
        "range": 0.0
    }


def test_stats_multiple_values(client):
    response = client.get("/api/stats?v=6&v=2&v=4")

    assert response.status_code == 200
    assert response.json == {
        "count": 3,
        "mean": 4.0,
        "min": 2.0,
        "max": 6.0,
        "variance": 4.0,
        "median": 4.0,
        "range": 4.0
    }


def test_stats_even_values(client):
    response = client.get("/api/stats?v=2&v=4")

    assert response.status_code == 200
    assert response.json == {
        "count": 2,
        "mean": 3.0,
        "min": 2.0,
        "max": 4.0,
        "variance": 2.0,
        "median": 3.0,
        "range": 2.0
    }