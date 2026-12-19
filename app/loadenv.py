
import os
import dotenv
from .settings import main_app
from .db import DATABASE
from chat_app.models import MailSettings

def seed_mail_settings():
    host = os.getenv("SMTP_HOST")
    port = os.getenv("SMTP_PORT")
    email = os.getenv("SMTP_EMAIL")
    password = os.getenv("SMTP_PASSWORD")

    if not (host and port and email and password):
        print("УВАГА: заповніть SMTP у .env")
        return

    with main_app.app_context():
        settings = MailSettings.query.first()

        if settings is None:
            settings = MailSettings()
            DATABASE.session.add(settings)

        settings.host = host
        settings.port = int(port)
        settings.email = email
        settings.password = password
        DATABASE.session.commit()


def migration():
    dotenv.load_dotenv()

    os.system(os.getenv("INIT_DB"))
    os.system(os.getenv("MIGRATE_DB"))
    os.system(os.getenv("UPGRADE_DB"))

    seed_mail_settings()
