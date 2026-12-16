import itsdangerous
from app.settings import main_app

CONFIRM_MAX_AGE = 60 * 60

SALT = "email-confirm"

def _serializer():
    return itsdangerous.URLSafeTimedSerializer(main_app.secret_key, salt = SALT)

def make_confirm_token(email, password_hash):
    return _serializer().dumps({"email": email, "password": password_hash})

def read_confirm_token(token):
    try:
        return _serializer().loads(token, max_age = CONFIRM_MAX_AGE)
    except itsdangerous.BadData:
        return None