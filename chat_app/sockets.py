import flask
import flask_login
from flask_socketio import join_room, leave_room
from app.settings import main_app, socketio_server
from app.db import DATABASE as DB
from .models import Chat, Message, User

online_users = {}
OFFLINE_DELAY = 3

def get_chat(chat_id):
    if not flask_login.current_user.is_authenticated:
        return None

    chat = Chat.query.get(chat_id)

    if chat is None or flask_login.current_user not in chat.users:
        return None

    return chat


def get_member_data(user):
    birth_date = ""

    if user.birth_date:
        birth_date = user.birth_date.strftime("%Y-%m-%d")

    return {
        "id": user.id,
        "name": user.get_display_name(),
        "initials": user.get_initials(),
        "username": user.username,
        "gender": user.gender,
        "birth_date": birth_date,
        "is_online": user.id in online_users
    }


def send_members(chat, to = None):
    members = []

    for user in chat.users:
        members.append(get_member_data(user))

    socketio_server.emit(
        "members",
        {"members": members},
        to = to or f"room_of_group_{chat.id}"
    )


def send_members_to_user_chats(user):
    for chat in user.chats:
        send_members(chat)


def send_members_changed(chat):
    send_members(chat)

    socketio_server.emit(
        "members_count",
        {"chat_id": chat.id, "total": len(chat.users)}
    )

@socketio_server.on("connect")
def handle_connect():
    if not flask_login.current_user.is_authenticated:
        return

    user = flask_login.current_user

    if user.id not in online_users:
        online_users[user.id] = set()

    online_users[user.id].add(flask.request.sid)

    send_members_to_user_chats(user)

@socketio_server.on("disconnect")
def handle_disconnect():
    if not flask_login.current_user.is_authenticated:
        return

    user_id = flask_login.current_user.id
    tabs = online_users.get(user_id, set())
    tabs.discard(flask.request.sid)

    if not tabs:
        socketio_server.start_background_task(set_offline, user_id)


def set_offline(user_id):
    socketio_server.sleep(OFFLINE_DELAY)

    if online_users.get(user_id):
        return

    online_users.pop(user_id, None)

    with main_app.app_context():
        user = DB.session.get(User, user_id)
        send_members_to_user_chats(user)


@socketio_server.on("join_group_room")
def handle_join_group_room(data):
    chat = get_chat(data.get("chat_id"))

    if chat:
        join_room(f"room_of_group_{chat.id}")
        send_members(chat, to = flask.request.sid)


@socketio_server.on("message")
def handle_message_send(data):
    chat = get_chat(data.get("chat_id"))
    text = str(data.get("message", "")).strip()

    if chat is None or text == "":
        return

    new_message = Message(
        user_id = flask_login.current_user.id,
        chat_id = chat.id,
        content = text
    )

    DB.session.add(new_message)
    DB.session.commit()

    socketio_server.emit(
        "message",
        {
            "chat_id": chat.id,
            "user_id": new_message.user_id,
            "name": flask_login.current_user.get_display_name(),
            "initials": flask_login.current_user.get_initials(),
            "content": new_message.content,
            "time": new_message.get_time()
        },
        to = f"room_of_group_{chat.id}"
    )


@socketio_server.on("leave_chat")
def handle_leave_chat(data):
    chat = get_chat(data.get("chat_id"))
    user = flask_login.current_user

    if chat is None or chat.user_id == user.id:
        return

    chat.users.remove(user)
    DB.session.commit()

    socketio_server.emit(
        "user_left",
        {
            "chat_id": chat.id,
            "user_id": user.id,
            "name": user.get_display_name()
        },
        to = f"room_of_group_{chat.id}"
    )

    leave_room(f"room_of_group_{chat.id}")
    send_members_changed(chat)
