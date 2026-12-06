from app import app, config
from app.config import Config

if __name__ == "__main__":
    host = config.get("SERVER_HOST")
    port = config.get("SERVER_PORT")
    app.run(host=host, port=port, debug=True)