from decimal import Decimal
from app.models import User, Item


def test_password_is_hashed():
    user = User(username="test_user")
    user.set_password("test_password")

    assert user.password_hash != "test_password"
    assert user.check_password("test_password") is True


def test_password_hashes_are_unique():
    first = User(username="first")
    second = User(username="second")

    first.set_password("same_password")
    second.set_password("same_password")

    assert first.password_hash != second.password_hash


def test_check_correct_password():
    user = User(username="test_user")
    user.set_password("test_password")

    assert user.check_password("test_password") is True


def test_check_incorrect_password():
    user = User(username="test_user")
    user.set_password("test_password")

    assert user.check_password("wrong_password") is False


def test_item_to_dict():
    item = Item(
        id=1,
        name="Dog Food",
        description="Premium food",
        category="Food",
        animal_type="Dog",
        price=Decimal("19.99"),
        stock=10,
        image_url="dog_food.jpg"
    )

    result = item.to_dict()

    assert result["id"] == 1
    assert result["name"] == "Dog Food"
    assert result["price"] == 19.99
    assert result["stock"] == 10
    assert result["image_url"] == "dog_food.jpg"


def test_item_to_dict_without_image():
    item = Item(
        id=2,
        name="Cat Toy",
        description="Interactive toy",
        category="Toys",
        animal_type="Cat",
        price=Decimal("9.99"),
        stock=0,
        image_url=None
    )

    result = item.to_dict()

    assert result["image_url"] is None
    assert result["stock"] == 0
    assert result["price"] == 9.99