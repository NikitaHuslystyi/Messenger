import datetime
import flask_login
from sqlalchemy import Constraint
from app.db import DATABASE as DB

class User(DB.Model, flask_login.UserMixin):
    
    id = DB.Column(DB.Integer, primary_key = True)
    email = DB.Column(DB.String, unique = True)
    
    password = DB.Column(DB.String)
    first_name = DB.Column(DB.String)
    last_name = DB.Column(DB.String)
    username = DB.Column(DB.String, unique = True)
    gender = DB.Column(DB.Boolean)
    birth_date = DB.Column(DB.DateTime)
    avatar_path = DB.Column(DB.String)
    
    chat = DB.relationship(
        "Chat",
        back_populates = "user",
        uselist = False
    )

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

    @property
    def initials(self):
        if self.first_name and self.last_name:
            return (self.first_name[0] + self.last_name[0]).upper()

        return self.email[0].upper()

    @property
    def display_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"

        if self.username:
            return self.username

        return self.email.split("@")[0]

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

    messages = DB.relationship(
        "Message",
        back_populates = "chat",
        uselist = True,
        cascade = "all, delete-orphan"
    )


class Message(DB.Model):
    id = DB.Column(DB.Integer, primary_key = True)
    content = DB.Column(DB.String)
    
    user_id = DB.Column(
        DB.Integer, 
        DB.ForeignKey("user.id", name="fk_message_user_id")
    )
    
    chat_id = DB.Column(
        DB.Integer,
        DB.ForeignKey("chat.id", name = "fk_message_chat_id")
    )

    created_at = DB.Column(DB.DateTime, default = datetime.datetime.now)

    user = DB.relationship(
        "User",
        back_populates = "messages"
    )

    chat = DB.relationship(
        "Chat",
        back_populates = "messages"
    )

    @property
    def time(self):
        if self.created_at is None:
            return ""

        return self.created_at.strftime("%I:%M %p")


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