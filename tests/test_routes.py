import pytest


# Основні маршрути
@pytest.mark.parametrize("endpoint", ["/", "/health"])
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
def test_get_items(client, admin_headers, endpoint, status):
    response = client.get(endpoint, headers=admin_headers)

    assert response.status_code == status
    assert response.is_json


# POST
def test_add_item(client, admin_headers, valid_item):
    response = client.post(
        "/items", json=valid_item, headers=admin_headers
    )

    assert response.status_code == 201
    assert response.json["item"]["name"] == valid_item["name"]


# PUT
def test_update_item(client, admin_headers, valid_item):
    valid_item["price"] = 10.99

    response = client.put(
        "/items/1", json=valid_item, headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json["item"]["price"] == 10.99


# DELETE
def test_delete_item(client, admin_headers):
    response = client.delete("/items/1", headers=admin_headers)

    assert response.status_code == 200
    assert client.get(
        "/items/1", headers=admin_headers
    ).status_code == 404


# Управління каталогом
def test_replace_catalog(client, admin_headers, valid_item):
    response = client.put(
        "/items", json=[valid_item], headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json["total_items"] == 1


def test_delete_catalog(client, admin_headers):
    response = client.delete("/items", headers=admin_headers)

    assert response.status_code == 200
    assert client.get(
        "/items", headers=admin_headers
    ).json == []


# Неіснуючі товари
@pytest.mark.parametrize("method", ["PUT", "DELETE"])
def test_item_not_found(client, admin_headers, valid_item, method):
    response = client.open(
        "/items/999",
        method=method,
        json=valid_item,
        headers=admin_headers
    )

    assert response.status_code == 404


# Перевірка вхідних даних
@pytest.mark.parametrize("field,value", [
    ("name", ""),
    ("price", -10),
    ("price", "invalid"),
    ("stock", -1),
    ("stock", "invalid"),
    ("image_url", 123),
])
def test_invalid_item(client, admin_headers, valid_item, field, value):
    valid_item[field] = value

    response = client.post(
        "/items", json=valid_item, headers=admin_headers
    )

    assert response.status_code == 400


def test_missing_field(client, admin_headers, valid_item):
    del valid_item["name"]

    response = client.post(
        "/items", json=valid_item, headers=admin_headers
    )

    assert response.status_code == 400


def test_invalid_catalog(client, admin_headers):
    response = client.put(
        "/items", json={}, headers=admin_headers
    )

    assert response.status_code == 400