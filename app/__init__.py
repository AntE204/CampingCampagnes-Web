from flask import Flask
from .config import Config
from mailjet_rest import Client

app = Flask(__name__)
config = Config("config.json")
mailjet = Client(
    auth=(
        config.get("MAILJET_API_KEY") or "e86598b454882f5b44c864d716fa6fc6",
        config.get("MAILJET_API_SECRET") or "6582247cceb1bd2bc8b394fc08359a40"
    ),
version="v3.1")

app.config["SECRET_KEY"] = config.get("FLASK_SECRET_KEY")

from app import routes, error_handlers