import flask
from .settings import main_app
from chat_app.views import render_reg, render_reg_success, render_confirm_email, render_auth, render_chat, render_logout, render_chat_search, render_chat_create, render_chat_delete, render_chat_join, render_settings, render_opened_chat
from chat_app.app import chat_app_blueprint

main_app.add_url_rule(
    rule = "/",
    view_func = lambda: flask.redirect("/reg"),
    endpoint = "index"
)

main_app.add_url_rule(
    rule = "/reg",
    view_func = render_reg,
    methods = ["GET", "POST"]
)

main_app.add_url_rule(
    rule = "/reg/success",
    view_func = render_reg_success,
    methods = ["GET"]
)

main_app.add_url_rule(
    rule = "/confirm/<token>",
    view_func = render_confirm_email,
    endpoint = "confirm_email",
    methods = ["GET"]
)

main_app.add_url_rule(
    rule = "/auth",
    view_func = render_auth,
    methods = ["GET", "POST"]
)

main_app.add_url_rule(
    rule = "/logout",
    view_func = render_logout,
    methods = ["GET", "POST"]
)

main_app.add_url_rule(
    rule = "/chat",
    view_func = render_chat,
    methods = ["GET"]
)

main_app.add_url_rule(
    rule = "/chat/search",
    view_func = render_chat_search,
    methods = ["GET"]
)

main_app.add_url_rule(
    rule = "/chat/create",
    view_func = render_chat_create,
    methods = ["POST"]
)

main_app.add_url_rule(
    rule = "/chat/delete",
    view_func = render_chat_delete,
    methods = ["POST"]
)

main_app.add_url_rule(
    rule = "/chat/<int:chat_id>/join",
    view_func = render_chat_join,
    methods = ["POST"]
)

main_app.add_url_rule(
    rule = "/settings",
    view_func = render_settings,
    methods = ["POST"]
)

main_app.add_url_rule(
    rule = "/chats/<int:chat_id>/",
    view_func = render_opened_chat,
    methods = ["GET"]
)

main_app.register_blueprint(blueprint = chat_app_blueprint)
