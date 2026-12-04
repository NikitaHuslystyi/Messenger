import flask_login
from sqlalchemy import Constraint
from app.db import DATABASE as DB

# uq_user_email
# uq - unique - названіе ограніченія
# user - табліца
# email - поле

class User(DB.Model, flask_login.UserMixin):
    
    # Тип поля указываем первым
    id = DB.Column(DB.Integer, primary_key = True)
    email = DB.Column(DB.String, unique = True)
    
    # password
    password = DB.Column(DB.String)

    first_name = DB.Column(DB.String)
    last_name = DB.Column(DB.String)
    username = DB.Column(DB.String)
    gender = DB.Column(DB.Boolean)
    birth_date = DB.Column(DB.DateTime)
    avatar_path = DB.Column(DB.String)
    
    # Власний чат користувача (він його створив).
    # uselist=False - у користувача може бути лише один власний чат
    chat = DB.relationship(
        "Chat",
        back_populates = "user",
        uselist = False
    )

    # Усі чати, учасником яких є користувач (many-to-many)
    chats = DB.relationship(
        "Chat",
        back_populates = "users",
        secondary = "user_chat"
    )

    messages = DB.relationship(
        "Message",
        back_populates = "user",
        uselist = True
    )

class Chat(DB.Model):
    table_args = (
        DB.UniqueConstraint("user_id", name = "uq_chat_user_id"),
    )

    id = DB.Column(DB.Integer, primary_key = True)
    title = DB.Column(DB.String)
    
    user_id = DB.Column(
        DB.Integer, 
        DB.ForeignKey("user.id", name="fk_chat_user_id")
    )
    
    user = DB.relationship(
        "User",
        back_populates = "chat"
    )

    users = DB.relationship(
        "User",
        back_populates = "chats",
        secondary = "user_chat"
    )


class Message(DB.Model):
    id = DB.Column(DB.Integer, primary_key = True)
    content = DB.Column(DB.String)
    
    user_id = DB.Column(
        DB.Integer, 
        DB.ForeignKey("user.id", name="fk_message_user_id")
    )
    
    user = DB.relationship(
        "User",
        back_populates = "messages"
    )


class MailSettings(DB.Model):
    id = DB.Column(DB.Integer, primary_key = True)
    host = DB.Column(DB.String)
    port = DB.Column(DB.Integer)
    email = DB.Column(DB.String)
    password = DB.Column(DB.String)


class UserChat(DB.Model):
    table_args = (
        DB.UniqueConstraint("user_id", "chat_id", name = "uq_user_chat_user_id_chat_id"),
    )

    id = DB.Column(DB.Integer, primary_key = True)

    user_id = DB.Column(
        DB.Integer,
        DB.ForeignKey("user.id", name = "fk_user_chat_user_id"),
        nullable = False
    )

    chat_id = DB.Column(
        DB.Integer,
        DB.ForeignKey("chat.id", name = "fk_user_chat_chat_id"),
        nullable = False
    )