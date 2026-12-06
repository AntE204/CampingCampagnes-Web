from app import app
from flask import redirect, url_for

@app.errorhandler(403)
def forbidden(error):
    return redirect(url_for("index"))

@app.errorhandler(404)
def not_found(error):
    return redirect(url_for("index"))

@app.errorhandler(405)
def method_not_allowed(error):
    return redirect(url_for("index"))