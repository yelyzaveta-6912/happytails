import click

from decimal import Decimal
from .models import db, User, Item


def seed_database():
    products = [
        ("Premium Dry Dog Food", "Balanced nutrition for adult dogs",
         "Food", "Dog", "29.99", 50, "dog_food.jpg"),

        ("Salmon Cat Food", "Premium salmon food for adult cats",
         "Food", "Cat", "19.99", 40, "cat_food.jpg"),

        ("Rubber Chew Toy", "Durable rubber toy for dogs",
         "Toys", "Dog", "8.99", 75, "chew_toy.jpg"),

        ("Cat Scratching Post", "Natural sisal scratching post",
         "Accessories", "Cat", "34.99", 20, "scratching_post.jpg"),

        ("Soft Pet Bed", "Comfortable bed for small pets",
         "Beds", "All", "39.99", 15, "pet_bed.jpg"),

        ("Bird Seed Mix", "Natural seed mix for pet birds",
         "Food", "Bird", "12.49", 35, "bird_food.jpg"),

        ("Hamster Wooden House", "Natural wooden hamster shelter",
         "Accessories", "Hamster", "14.99", 25, "hamster_house.jpg"),

        ("Adjustable Dog Leash", "Adjustable leash for daily walks",
         "Accessories", "Dog", "15.99", 45, "dog_leash.jpg"),

        ("Gentle Pet Shampoo", "Gentle shampoo for sensitive skin",
         "Hygiene", "All", "11.99", 30, "pet_shampoo.jpg"),

        ("Interactive Cat Toy", "Interactive feather toy for cats",
         "Toys", "Cat", "9.99", 60, "cat_toy.jpg")
    ]

    for name, description, category, animal, price, stock, image in products:
        existing = Item.query.filter_by(name=name).first()

        if existing is None:
            item = Item(
                name=name,
                description=description,
                category=category,
                animal_type=animal,
                price=Decimal(price),
                stock=stock,
                image_url=image
            )

            db.session.add(item)

    db.session.commit()
    click.echo("Product catalog initialized successfully.")


def register_commands(app): # Реєстрація власних команд Flask CLI

    @app.cli.command("seed-db") # Команда наповнення каталогу
    def seed_db_command():
        seed_database()

    @app.cli.command("create-user") # Команда створення користувача
    @click.option("--username", prompt=True)
    @click.option(
        "--role",
        type=click.Choice(["user", "admin"]),
        default="user"
    )
    @click.password_option()
    def create_user_command(username, role, password):
        if User.query.filter_by(username=username).first():
            raise click.ClickException("Username already exists.")

        user = User(username=username, role=role)
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        click.echo(f"User '{username}' created with role '{role}'.")
