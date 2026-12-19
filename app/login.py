import flask_login

from .settings import main_app
from chat_app.models import User

main_app.secret_key = "megaprogrammer_228_67"

login_manager = flask_login.LoginManager(
    app = main_app
)

@login_manager.user_loader 
def load_user(user_id):
    return User.query.get(user_id)