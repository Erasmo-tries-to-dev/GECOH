from functools import wraps
from flask import session, redirect, url_for, flash, request
from models.user import PERMISSIONS, get_user_by_email, get_user_by_id
from models.flag import get_flag_by_id, get_flag_by_name
from models.user import get_permissions
from flask import jsonify


def is_authenticated(session):
    return session.get("user_id") is not None


def is_active_user(session):
    user = get_user_by_id(session.get("user_id"))
    return user and user.get("is_active")


def get_user_id(session):
    return session.get("user_id")


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_authenticated(session):
            flash("Necesitas iniciar sesion para acceder al sitio", "error")
            return redirect(url_for("login.login"))
        if not is_active_user(session):
            session.clear()
            flash(
                "Tu usuario ha sido inhabilitado. Contacta con un administrador.",
                "error",
            )
            return redirect(url_for("login.login"))
        return f(*args, **kwargs)

    return decorated_function


def has_permissions(session, role):
    user = get_user_by_email(session.get("user_id"))["id_role"]
    return user == role


def role_required(id_role):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not is_authenticated(session):
                flash("Necesitas iniciar sesion para acceder al sitio", "error")
                return redirect(url_for("login.login"))
            if not has_permissions(session, id_role):
                flash("No tienes permisos para realizar esta accion.", "error")
                return redirect(url_for("user_management.user_management_list"))
            return f(*args, **kwargs)

        return wrapper

    return decorator


def admin_flag_protected(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        admin_flag = get_flag_by_name("Modo mantenimiento de administrador")
        if admin_flag and admin_flag["state"]:
            user = get_user_by_id(session.get("user_id"))

            if user and user.get("is_sys_admin"):
                return f(*args, **kwargs)

            session.pop(str(session.get("user_id")), None)
            session.clear()
            return redirect(url_for("login.login", flag_message=admin_flag["message"]))

        return f(*args, **kwargs)

    return wrapper


def check_permissions(permission):
    user = get_user_by_id(session.get("user_id"))
    if user["is_sys_admin"]:
        return True
    permissions = get_permissions(user["role"])
    return user is not None and permission in permissions


def check(permission):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not check_permissions(permission):
                flash("No tienes permisos para realizar esta accion.", "error")
                return redirect("/")
            return f(*args, **kwargs)

        return wrapper

    return decorator


def sys_admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        user = get_user_by_id(session.get("user_id"))
        if not user or not user.get("is_sys_admin"):
            flash("No tienes permisos para realizar esta accion.", "error")
            return redirect("/")
        return f(*args, **kwargs)

    return wrapper


def check_portal_maintenance(f):
    """
    Verifica si el portal público está en modo mantenimiento.
    Se aplica a las rutas de la API pública.
    """

    @wraps(f)
    def wrapper(*args, **kwargs):
        maintenance_flag = get_flag_by_name("Modo mantenimiento portal público")

        if maintenance_flag and maintenance_flag["state"]:
            # Devuelve un error 503 con el mensaje de mantenimiento
            # La app de Vue deberá interpretar este error
            return (
                jsonify(
                    {"error": "MAINTENANCE", "message": maintenance_flag["message"]}
                ),
                503,
            )

        return f(*args, **kwargs)

    return wrapper


def check_reviews_enabled(f):
    """
    Verifica si las reseñas están habilitadas en el portal.
    Se aplica a las rutas de la API que crean o modifican reseñas.
    """

    @wraps(f)
    def wrapper(*args, **kwargs):
        reviews_flag = get_flag_by_name("Modo reseñas activadas")

        if reviews_flag and not reviews_flag["state"]:
            # Devuelve un error 403 Forbidden (Prohibido)
            return (
                jsonify(
                    {
                        "error": "REVIEWS_DISABLED",
                        "message": reviews_flag["message"],
                    }
                ),
                403,
            )

        return f(*args, **kwargs)

    return wrapper
