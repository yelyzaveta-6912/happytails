import pytest


@pytest.mark.parametrize("username,password,status", [
    ("admin", "test_admin_password", 200),
    ("customer", "test_customer_password", 200),
    ("customer", "wrong_password", 401),
    ("unknown_user", "password", 401),
])
def test_authentication(client, username, password, status):
    response = client.get("/items", auth=(username, password))

    assert response.status_code == status


def test_without_authentication(client):
    response = client.get("/items")

    assert response.status_code == 401


def test_customer_permissions(client, customer_auth):
    response = client.delete("/items/1", auth=customer_auth)

    assert response.status_code == 403