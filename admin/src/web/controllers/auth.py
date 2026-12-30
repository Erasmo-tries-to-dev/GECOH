from flask import Blueprint
from flask import request, session, redirect, url_for, render_template, flash
from models.user import check_user

login_bp = Blueprint("login", __name__, url_prefix="/auth")


@login_bp.route("/login", methods=["GET"])
def login():
    return render_template("auth/login.html")


@login_bp.route("/login", methods=["POST"])
def login_post():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "").strip()

    if not email or not password:
        flash("Debe ingresar su correo y contraseña.", "error")
        return render_template("auth/login.html")

    user = check_user(email, password)

    if not user:
        flash("Credenciales inválidas.", "error")
        return render_template("auth/login.html")

    if not user.is_active:
        flash("El usuario está bloqueado.", "error")
        return render_template("auth/login.html")

    session["user_id"] = user.id
    flash("Sesión iniciada con éxito.", "success")
    return redirect(url_for("home"))


@login_bp.route("/logout")
def logout():
    if session.get("user_id"):
        session.pop("user_id", None)
        session.clear()
        flash("Sesión cerrada con exito", "success")
    else:
        flash("Sesion no activa", "error")
    return redirect(url_for("login.login"))
