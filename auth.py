import os
import secrets
import hmac

from functools import wraps
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify,
    abort
)

from werkzeug.security import check_password_hash

auth = Blueprint("auth", __name__)


# LOGIN PROTECTION

def login_required(function):

    @wraps(function)
    def decorated_function(*args, **kwargs):

        if not session.get("logged_in"):

            if request.path.startswith("/api/"):
                return jsonify({
                    "error": "Authentication required"
                }), 401

            return redirect(url_for("auth.login"))

        return function(*args, **kwargs)

    return decorated_function


# CSRF PROTECTION

def csrf_token():

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    return session["csrf_token"]


def validate_csrf():

    expected = session.get("csrf_token", "")
    submitted = request.form.get("csrf_token", "")

    if not expected or not hmac.compare_digest(
        expected, submitted
    ):
        abort(403)


# LOGIN PAGE

@auth.route("/login", methods=["GET", "POST"])
def login():

    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        validate_csrf()

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        admin_username = os.environ.get(
            "FRAUDGUARD_USERNAME", "analyst"
        )

        password_hash = os.environ.get(
            "FRAUDGUARD_PASSWORD_HASH", ""
        )

        if not password_hash:
            flash("Administrator account is not configured.")

        elif (
            username == admin_username
            and check_password_hash(password_hash, password)
        ):

            session.clear()
            session["logged_in"] = True
            session["username"] = username
            session.permanent = True

            return redirect(url_for("dashboard"))

        else:
            flash("Invalid username or password.")

    return render_template("login.html")


# LOGOUT

@auth.route("/logout", methods=["POST"])
@login_required
def logout():

    validate_csrf()
    session.clear()

    return redirect(url_for("auth.login"))