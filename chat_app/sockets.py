import flask_login
from flask_socketio import join_room, leave_room

from app.settings import socketio_server
from app.db import DATABASE as DB
from .models import Chat, Message

def get_chat(chat_id):
    if not flask_login.current_user.is_authenticated:
        return None

    chat = Chat.query.get(chat_id)

    if chat is None or flask_login.current_user not in chat.users:
        return None

    return chat


@socketio_server.on("join_group_room")
def handle_join_group_room(data):
    chat = get_chat(data.get("chat_id"))

    if chat:
        join_room(f"room_of_group_{chat.id}")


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
            "name": flask_login.current_user.display_name,
            "initials": flask_login.current_user.initials,
            "content": new_message.content,
            "time": new_message.time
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
            "name": user.display_name
        },
        to = f"room_of_group_{chat.id}"
    )

    leave_room(f"room_of_group_{chat.id}")
