from flask import Blueprint, flash, request
from flask import render_template
from models.flag.__init__ import (
    get_all_flags,
    toggle_flag as service_toggle_flag,
    edit_flag_message as service_edit_flag_message,
)
from web.handlers.auth.auth import login_required, sys_admin_required

bp = Blueprint("flags", __name__)


@bp.route("/", methods=["GET"])
@login_required
@sys_admin_required
def get_flags():
    flags = get_all_flags()
    return render_template("flag/flags.html", flags=flags)


@bp.route("/<int:flag_id>", methods=["POST"])
@login_required
@sys_admin_required
def toggle_flag(flag_id):
    retu = service_toggle_flag(flag_id)
    if "error_message" in retu:
        flash(retu["error_message"], "error")
        flags = get_all_flags()
        return render_template("flag/flags.html", flags=flags)
    flash("Estado de la bandera modificado correctamente", "success")
    flags = get_all_flags()
    return render_template("flag/flags.html", flags=flags)


@bp.route("/<int:flag_id>/editar-mensaje", methods=["POST"])
@login_required
@sys_admin_required
def edit_flag_message(flag_id):
    new_message = request.form.get("message")
    if len(new_message) > 30:
        flash("El mensaje no puede tener más de 30 caracteres", "error")
        flags = get_all_flags()
        return render_template("flag/flags.html", flags=flags)
    retu = service_edit_flag_message(flag_id, new_message)
    flags = get_all_flags()
    if "error_message" in retu:
        flash(retu["error_message"], "error")
        return render_template("flag/flags.html", flags=flags)
    return render_template("flag/flags.html", flags=flags)
