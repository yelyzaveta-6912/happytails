from decimal import Decimal, InvalidOperation
from flask import Blueprint, request, jsonify
from .models import db, Item
from .auth import auth

bp = Blueprint("api", __name__) # Групування маршрутів


def validate_text_fields(data): # Перевірка текстових полів
    text_fields = {
        "name": 150,
        "description": 5000,
        "category": 80,
        "animal_type": 50
    }

    for field, max_length in text_fields.items():
        value = data[field]

        if not isinstance(value, str) or not value.strip():
            return f"Invalid value for {field}"

        if len(value) > max_length:
            return f"{field} is too long"

    return None


def validate_price(value): # Перевірка ціни
    try:
        price = Decimal(str(value))

        if not price.is_finite() or not 0 <= price <= Decimal("99999999.99"):
            return "Invalid price"

        if price != price.quantize(Decimal("0.01")):
            return "Price must have no more than two decimal places"

    except (InvalidOperation, ValueError, TypeError):
        return "Invalid price"

    return None


def validate_item(data): # Перевірка вхідних даних
    required_fields = [
        "name",
        "description",
        "category",
        "animal_type",
        "price",
        "stock"
    ]

    if not isinstance(data, dict):
        return "JSON object is required"

    for field in required_fields:
        if field not in data:
            return f"Missing required field: {field}"

    error = validate_text_fields(data)
    if error:
        return error

    error = validate_price(data["price"])
    if error:
        return error

    if type(data["stock"]) is not int:
        return "Stock must be an integer"

    if not 0 <= data["stock"] <= 2147483647:
        return "Stock is out of range"

    image_url = data.get("image_url")

    if image_url is not None:
        if not isinstance(image_url, str) or len(image_url) > 255:
            return "Invalid image URL"

    return None


def create_item(data): # Створення об'єкта товару
    return Item(
        name=data["name"],
        description=data["description"],
        category=data["category"],
        animal_type=data["animal_type"],
        price=Decimal(str(data["price"])),
        stock=data["stock"],
        image_url=data.get("image_url")
    )


# GET /items
@bp.get("/items")
@auth.login_required(role=["user", "admin"])
def get_items():
    items = Item.query.order_by(Item.id).all()

    return jsonify([item.to_dict() for item in items]), 200


# GET /items/<id>
@bp.get("/items/<int:item_id>")
@auth.login_required(role=["user", "admin"])
def get_item(item_id):
    item = db.session.get(Item, item_id)

    if item is None:
        return jsonify({"error": "Item not found"}), 404

    return jsonify(item.to_dict()), 200


# POST /items
@bp.post("/items")
@auth.login_required(role="admin")
def add_item():
    data = request.get_json(silent=True)
    error = validate_item(data)

    if error:
        return jsonify({"error": error}), 400

    item = create_item(data)

    db.session.add(item)
    db.session.commit()

    return jsonify({
        "message": "Item created successfully",
        "item": item.to_dict()
    }), 201


# PUT /items
@bp.put("/items")
@auth.login_required(role="admin")
def replace_catalog():
    data = request.get_json(silent=True)

    if not isinstance(data, list) or not data:
        return jsonify({
            "error": "Non-empty JSON array is required"
        }), 400

    for item_data in data:
        error = validate_item(item_data)

        if error:
            return jsonify({"error": error}), 400

    Item.query.delete()

    for item_data in data:
        db.session.add(create_item(item_data))

    db.session.commit()

    return jsonify({
        "message": "Catalog replaced successfully",
        "total_items": len(data)
    }), 200


# PUT /items/<id>
@bp.put("/items/<int:item_id>")
@auth.login_required(role="admin")
def update_item(item_id):
    item = db.session.get(Item, item_id)

    if item is None:
        return jsonify({"error": "Item not found"}), 404

    data = request.get_json(silent=True)
    error = validate_item(data)

    if error:
        return jsonify({"error": error}), 400

    item.name = data["name"]
    item.description = data["description"]
    item.category = data["category"]
    item.animal_type = data["animal_type"]
    item.price = Decimal(str(data["price"]))
    item.stock = data["stock"]
    item.image_url = data.get("image_url")

    db.session.commit()

    return jsonify({
        "message": "Item updated successfully",
        "item": item.to_dict()
    }), 200


# DELETE /items
@bp.delete("/items")
@auth.login_required(role="admin")
def delete_catalog():
    deleted_count = Item.query.delete()

    db.session.commit()

    return jsonify({
        "message": "Catalog deleted successfully",
        "deleted_items": deleted_count
    }), 200


# DELETE /items/<id>
@bp.delete("/items/<int:item_id>")
@auth.login_required(role="admin")
def delete_item(item_id):
    item = db.session.get(Item, item_id)

    if item is None:
        return jsonify({"error": "Item not found"}), 404

    db.session.delete(item)
    db.session.commit()

    return jsonify({
        "message": "Item deleted successfully"
    }), 200


@bp.get("/api/stats") # Обчислення статистичних показників для демонстрації роботи CI
def stats():
    values = request.args.getlist("v", type=float)

    if not values:
        return jsonify(error="No values provided"), 400

    mean = sum(values) / len(values)

    if len(values) > 1:
        var = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
    else:
        var = 0.0

    sorted_values = sorted(values) # Обчислення медіани
    middle = len(sorted_values) // 2

    if len(sorted_values) % 2 == 0:
        median = (sorted_values[middle - 1] + sorted_values[middle]) / 2
    else:
        median = sorted_values[middle]

    return jsonify(
        count=len(values),
        mean=mean,
        min=min(values),
        max=max(values),
        variance=var,
        median=median,
        range=max(values) - min(values) # Обчислення розмаху
    )