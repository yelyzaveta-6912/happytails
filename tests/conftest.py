import base64
from decimal import Decimal

import pytest

from app import create_app
from app.models import db, User, Item


@pytest.fixture
def app():
    application = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False
    })

    with application.app_context():
        admin = User(username="admin", role="admin")
        admin.set_password("test_admin_password")

        customer = User(username="customer", role="user")
        customer.set_password("test_customer_password")

        item = Item(
            name="Test Dog Food",
            description="Test product description",
            category="Food",
            animal_type="Dog",
            price=Decimal("19.99"),
            stock=10,
            image_url="test_food.jpg"
        )

        db.session.add_all([admin, customer, item])
        db.session.commit()

        yield application

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def basic_auth_header(username, password):
    credentials = f"{username}:{password}"
    encoded = base64.b64encode(credentials.encode()).decode()

    return {
        "Authorization": f"Basic {encoded}"
    }


@pytest.fixture
def admin_headers():
    return basic_auth_header(
        "admin", "test_admin_password"
    )


@pytest.fixture
def customer_headers():
    return basic_auth_header(
        "customer", "test_customer_password"
    )


@pytest.fixture
def valid_item():
    return {
        "name": "Ceramic Pet Bowl",
        "description": "Durable ceramic food bowl",
        "category": "Accessories",
        "animal_type": "All",
        "price": 12.99,
        "stock": 25,
        "image_url": "ceramic_bowl.jpg"
    }
