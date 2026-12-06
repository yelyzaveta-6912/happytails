from app.models import User, Item


def test_seed_database(app):
    runner = app.test_cli_runner()

    result = runner.invoke(args=["seed-db"])

    assert result.exit_code == 0
    assert Item.query.count() == 11

    # Повторне виконання не повинно створювати дублікати
    result = runner.invoke(args=["seed-db"])

    assert result.exit_code == 0
    assert Item.query.count() == 11


def test_create_user(app):
    runner = app.test_cli_runner()

    result = runner.invoke(args=[
        "create-user",
        "--username", "new_customer",
        "--role", "user",
        "--password", "test_password"
    ])

    assert result.exit_code == 0

    user = User.query.filter_by(username="new_customer").first()

    assert user is not None
    assert user.role == "user"
    assert user.check_password("test_password")


def test_create_duplicate_user(app):
    runner = app.test_cli_runner()

    result = runner.invoke(args=[
        "create-user",
        "--username", "admin",
        "--role", "admin",
        "--password", "test_password"
    ])

    assert result.exit_code != 0
    assert "Username already exists" in result.output