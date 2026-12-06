from flask import jsonify
from flask_httpauth import HTTPBasicAuth

from .models import User

auth = HTTPBasicAuth() # HTTP Basic Authentication


@auth.verify_password #Пошук користувача в SQLite та перевірка пароля
def verify_password(username, password):
    user = User.query.filter_by(username=username).first()

    if user and user.check_password(password):
        return user

    return None


@auth.get_user_roles #Визначення ролі користувача
def get_user_roles(user):
    return user.role


@auth.error_handler #Формування повідомлень про помилки у форматі JSON
def auth_error(status):
    messages = {
        401: "Authentication required or invalid credentials",
        403: "Access denied: insufficient permissions"
    }

    return jsonify({
        "error": messages.get(status, "Authentication error")
    }), status
