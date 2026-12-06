from flask import Flask
from .config import Config
from mailjet_rest import Client

app = Flask(__name__)
config = Config("config.json")
mailjet = Client(
    auth=(
        config.get("MAILJET_API_KEY") or "",
        config.get("MAILJET_API_SECRET") or ""
    ),
version="v3.1")

app.config["SECRET_KEY"] = config.get("FLASK_SECRET_KEY")

from app import routes, error_handlers