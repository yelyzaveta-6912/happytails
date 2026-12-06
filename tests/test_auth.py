import pytest

from tests.conftest import basic_auth_header


@pytest.mark.parametrize("username,password,status", [
    ("admin", "test_admin_password", 200),
    ("customer", "test_customer_password", 200),
    ("customer", "wrong_password", 401),
    ("unknown_user", "password", 401),
])
def test_authentication(client, username, password, status):
    headers = basic_auth_header(username, password)
    response = client.get("/items", headers=headers)

    assert response.status_code == status


def test_without_authentication(client):
    response = client.get("/items")

    assert response.status_code == 401


def test_customer_permissions(client, customer_headers):
    response = client.delete("/items/1", headers=customer_headers)

    assert response.status_code == 403