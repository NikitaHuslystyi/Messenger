import itsdangerous
from app.settings import main_app

# Скільки секунд діє посилання з листа (1 година)
CONFIRM_MAX_AGE = 60 * 60

# Окрема "сіль", щоб токен підтвердження пошти не можна було
# використати для чогось іншого, де підписується інша інформація
SALT = "email-confirm"


def _serializer():
    # secret_key задається в app/login.py. Беремо його в момент виклику,
    # а не під час імпорту, бо там він ще може бути не встановлений
    return itsdangerous.URLSafeTimedSerializer(main_app.secret_key, salt = SALT)


def make_confirm_token(email, password_hash):
    # Підписуємо дані: змінити їх у посиланні неможливо, не знаючи secret_key
    return _serializer().dumps({"email": email, "password": password_hash})


def read_confirm_token(token):
    # Повертає словник з даними, або None, якщо токен підроблений чи прострочений
    try:
        return _serializer().loads(token, max_age = CONFIRM_MAX_AGE)
    except itsdangerous.BadData:
        # BadData - базовий клас: BadSignature (підробка) і SignatureExpired (час вийшов)
        return None