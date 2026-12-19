import flask
import datetime
import re
import urllib.parse
import smtplib
import flask_login
import werkzeug.security
from app.db import DATABASE
from chat_app.models import User, Chat, Message
from chat_app.mail import send_code
from chat_app.tokens import make_confirm_token, read_confirm_token

def find_user(email):
    return User.query.filter(DATABASE.func.lower(User.email) == email.lower()).first()

def render_reg():
    if flask_login.current_user.is_authenticated:
        return flask.redirect("/chat")

    if flask.request.method == "POST":
        email = flask.request.form.get("email", "").strip().lower()
        password = flask.request.form.get("password")
        confirm_password = flask.request.form.get("confirm_password")

        if email and password and confirm_password:
            if password != confirm_password:
                data = {
                    "error": "Паролі не співпадають",
                    "email": email
                }
                return flask.render_template("registration.html", **data)

            if find_user(email):
                data = {
                    "error": "Користувач з такою поштою вже існує",
                    "email": email
                }
                return flask.render_template("registration.html", **data)

            password_hash = werkzeug.security.generate_password_hash(password)
            token = make_confirm_token(email, password_hash)

            confirm_url = flask.url_for("confirm_email", token = token, _external = True)

            try:
                send_code(email, confirm_url)

            except (smtplib.SMTPException, OSError, RuntimeError) as error:
                print(f"Помилка надсилання листа: {error}")
                data = {
                    "error": "Не вдалося надіслати лист. Перевірте пошту та спробуйте ще раз",
                    "email": email
                }
                return flask.render_template("registration.html", **data)

            flask.session["reg_email"] = email

            return flask.redirect("/reg/success")

        else:
            data = {
                "error": "Заповніть усі поля",
                "email": email
            }
            return flask.render_template("registration.html", **data)

    return flask.render_template("registration.html")


MAIL_PROVIDERS = {
    "gmail.com": "https://mail.google.com/mail/?authuser={email}",
    "googlemail.com": "https://mail.google.com/mail/?authuser={email}",
    "ukr.net": "https://mail.ukr.net/",
    "i.ua": "https://mail.i.ua/",
    "meta.ua": "https://webmail.meta.ua/",
    "outlook.com": "https://outlook.live.com/mail/?login_hint={email}",
    "hotmail.com": "https://outlook.live.com/mail/?login_hint={email}",
    "live.com": "https://outlook.live.com/mail/?login_hint={email}",
    "yahoo.com": "https://mail.yahoo.com/",
    "icloud.com": "https://www.icloud.com/mail",
    "me.com": "https://www.icloud.com/mail",
    "proton.me": "https://mail.proton.me/",
    "protonmail.com": "https://mail.proton.me/",
}


def get_mail_url(email):
    domain = email.rsplit("@", 1)[-1].lower()
    url = MAIL_PROVIDERS.get(domain)

    if url is None:
        return "mailto:" + email

    return url.replace("{email}", urllib.parse.quote(email))


def render_reg_success():
    email = flask.session.get("reg_email")

    if not email:
        return flask.redirect("/reg")

    return flask.render_template(
        "registration_success.html",
        email = email,
        mail_url = get_mail_url(email)
    )


def render_confirm_email(token):
    data = read_confirm_token(token)

    if data is None:
        return flask.render_template(
            "confirm_result.html",
            title = "Посилання недійсне",
            text = "Посилання застаріло або пошкоджене. Зареєструйтесь ще раз, і ми надішлемо нове.",
            button_text = "Створити обліковий запис",
            button_url = "/reg"
        )

    if not find_user(data["email"]):
        user = User(email = data["email"], password = data["password"])
        DATABASE.session.add(user)
        DATABASE.session.commit()

    flask.session.pop("reg_email", None)

    return flask.render_template(
        "confirm_result.html",
        title = "Пошту підтверджено",
        text = "Ваш обліковий запис створено. Тепер ви можете увійти.",
        button_text = "Увійти",
        button_url = "/auth"
    )


def render_auth():
    if flask_login.current_user.is_authenticated:
        return flask.redirect("/chat")

    if flask.request.method == "POST":
        email = flask.request.form.get("email", "").strip()
        password = flask.request.form.get("password")

        if not email or not password:
            return flask.render_template(
                "auth.html",
                error = "Заповніть усі поля",
                email = email
            )

        user = find_user(email)

        if user and werkzeug.security.check_password_hash(user.password, password):
            flask_login.login_user(user)
            return flask.redirect("/chat")

        return flask.render_template(
            "auth.html",
            error = "Невірна пошта або пароль",
            email = email
        )

    return flask.render_template("auth.html")


COLORS = ["#60a5fa", "#a855f7", "#34d399", "#f59e0b", "#ef4444", "#3b82f6", "#475569", "#14b8a6"]


def get_my_chats(user):
    chats = []

    for chat in user.chats:
        if chat != user.chat:
            chats.append(chat)

    chats.reverse()

    return chats


def render_chat_page(template = "chat.html", **data):
    user = flask_login.current_user

    return flask.render_template(
        template,
        own_chat = user.chat,
        chats = get_my_chats(user),
        colors = COLORS,
        **data
    )


def render_opened_chat(chat_id):
    if not flask_login.current_user.is_authenticated:
        return flask.redirect("/auth")

    user = flask_login.current_user
    chat = Chat.query.get(chat_id)

    if chat is None or user not in chat.users:
        return flask.redirect("/chat")

    messages = Message.query.filter_by(chat_id = chat_id).all()

    return render_chat_page(
        "opened_chat.html",
        opened_chat = chat,
        active_chat_id = chat.id,
        messages = messages
    )


def render_chat():
    if not flask_login.current_user.is_authenticated:
        return flask.redirect("/auth")

    return render_chat_page()


def render_chat_search():
    if not flask_login.current_user.is_authenticated:
        flask.abort(401)

    user = flask_login.current_user
    text = flask.request.args.get("q", "").strip().lower()

    if text == "":
        chats = get_my_chats(user)

    else:
        chats = []

        for chat in Chat.query.all():
            if text in chat.title.lower():
                chats.append(chat)

    return flask.render_template("chat_list.html", chats = chats, text = text, colors = COLORS)


def render_chat_create():
    if not flask_login.current_user.is_authenticated:
        return flask.redirect("/auth")

    user = flask_login.current_user
    title = flask.request.form.get("title", "").strip()

    if title == "":
        flask.flash("Введіть назву чату")

    elif len(title) > 30:
        flask.flash("Назва чату має бути не довшою за 30 символів")

    elif user.chat:
        flask.flash("Ви вже створили власний чат")

    else:
        chat = Chat(title = title, user = user)

        chat.users.append(user)

        DATABASE.session.add(chat)
        DATABASE.session.commit()

    return flask.redirect("/chat")


def render_chat_delete():
    if not flask_login.current_user.is_authenticated:
        return flask.redirect("/auth")

    chat = flask_login.current_user.chat

    if chat:
        DATABASE.session.delete(chat)
        DATABASE.session.commit()

    return flask.redirect("/chat")

def render_chat_join(chat_id):
    if not flask_login.current_user.is_authenticated:
        return flask.redirect("/auth")

    user = flask_login.current_user
    chat = Chat.query.get(chat_id)

    if chat is None:
        flask.flash("Цього чату вже не існує")

    elif user not in chat.users:
        chat.users.append(user)
        DATABASE.session.commit()

    return flask.redirect("/chat")

def find_username(username, user_id):
    return User.query.filter(
        DATABASE.func.lower(User.username) == username.lower(),
        User.id != user_id
    ).first()


def render_settings():
    if not flask_login.current_user.is_authenticated:
        return flask.redirect("/auth")

    user = flask_login.current_user

    first_name = flask.request.form.get("first_name", "").strip()
    last_name = flask.request.form.get("last_name", "").strip()
    username = flask.request.form.get("username", "").strip().lstrip("@")
    gender = flask.request.form.get("gender", "")
    birth_date = flask.request.form.get("birth_date", "")

    form = {
        "first_name": first_name,
        "last_name": last_name,
        "username": username,
        "gender": gender,
        "birth_date": birth_date
    }

    error = None

    if not (first_name and last_name and username and gender and birth_date):
        error = "Заповніть усі поля"

    elif gender not in ("male", "female"):
        error = "Оберіть стать зі списку"

    elif not re.fullmatch(r"[A-Za-z0-9_]{3,30}", username):
        error = "Імʼя користувача: від 3 до 30 символів, лише латиниця, цифри та _"

    elif find_username(username, user.id):
        error = "Користувач з таким імʼям користувача вже існує"

    else:
        try:
            birth_date = datetime.datetime.strptime(birth_date, "%Y-%m-%d")

        except ValueError:
            error = "Вкажіть коректну дату народження"

        else:
            if birth_date > datetime.datetime.now():
                error = "Дата народження не може бути в майбутньому"

    if error:
        return render_chat_page(
            settings_error = error,
            settings_form = form
        )

    user.first_name = first_name
    user.last_name = last_name
    user.username = username
    user.gender = gender == "male"
    user.birth_date = birth_date

    DATABASE.session.commit()

    return flask.redirect("/chat")


def render_logout():
    flask_login.logout_user()
    return flask.redirect("/auth")