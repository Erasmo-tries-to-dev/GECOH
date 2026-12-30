from flask import Blueprint, render_template, request, session
from web.handlers.auth.auth import (
    get_user_id,
    login_required,
    check,
    admin_flag_protected,
)
from models.user import (
    create_user,
    get_user_by_id,
    edit_user,
    delete_user_by_id,
    get_filtered_users,
    restore_user,
)
from models.user.user_forms import UserFilterForm, UserCreateForm, UserEditForm
from flask import redirect, url_for, flash

user_management_bp = Blueprint(
    "user_management", __name__, url_prefix="/user_management"
)


@user_management_bp.route("/list", methods=["GET"])
@login_required
@admin_flag_protected
@check("view_users")
def user_management_list():
    form = UserFilterForm(request.args)

    page = request.args.get("page", 1, type=int)
    sort = request.args.get("sort")
    order = request.args.get("order", "asc")

    email = form.email.data or None
    is_active_raw = form.is_active.data
    is_active_val = None
    if is_active_raw == "true":
        is_active_val = True
    elif is_active_raw == "false":
        is_active_val = False

    users = get_filtered_users(
        email=email,
        is_active=is_active_val,
        role=form.role.data,
        page=page,
        sort=sort,
        order=order,
    )

    return render_template(
        "user_management/user_list.html",
        users=users,
        form=form,
        sort=sort,
        order=order,
    )


@user_management_bp.route("/create", methods=["GET", "POST"])
@login_required
@admin_flag_protected
@check("create_user")
def user_management_create():
    form = UserCreateForm()

    if form.validate_on_submit():
        data = {
            "email": form.email.data,
            "name": form.name.data,
            "surname": form.surname.data,
            "password": form.password.data,
            "role": form.role.data,
            "is_active": bool(form.is_active.data),
            "is_sys_admin": bool(form.is_sys_admin.data),
        }
        result = create_user(data)

        if "restore_candidate" in result:
            user = result["restore_candidate"]
            return render_template(
                "user_management/user_create.html",
                form=form,
                restore_candidate=True,
                restore_id=user["id"],
            )

        if "error" in result:
            flash(result["error"], "error")
        else:
            flash("Usuario creado correctamente", "success")
            return redirect(url_for("user_management.user_management_list"))

    return render_template(
        "user_management/user_create.html",
        form=form,
        restore_candidate=False,
        restore_id=-1,
    )


@user_management_bp.route("/edit/<int:user_id>", methods=["GET", "POST"])
@login_required
@admin_flag_protected
@check("edit_user")
def user_management_edit(user_id):
    user_data = get_user_by_id(user_id)
    if not user_data:
        flash("Usuario no encontrado", "error")
        return redirect(url_for("user_management.user_management_list"))

    form = UserEditForm(data=user_data)

    if form.validate_on_submit():
        data = {
            "id": user_id,
            "email": form.email.data,
            "name": form.name.data,
            "surname": form.surname.data,
            "role": form.role.data,
            "is_sys_admin": bool(form.is_sys_admin.data),
        }

        if not (user_data.get("role") == "ADMIN" or user_data.get("is_sys_admin")):
            data["is_active"] = bool(form.is_active.data)
        else:
            data["is_active"] = user_data.get("is_active")

        if form.password.data:
            data["password"] = form.password.data

        result = edit_user(data)

        if "error" in result:
            flash(result["error"], "error")
        else:
            flash("Usuario actualizado correctamente", "success")
            return redirect(url_for("user_management.user_management_list"))

    return render_template("user_management/user_edit.html", form=form, user_id=user_id)


@user_management_bp.route("/delete/<int:user_id>", methods=["POST"])
@login_required
@admin_flag_protected
@check("delete_user")
def user_management_delete(user_id):
    try:
        result = delete_user_by_id(user_id)
        if "error" in result:
            flash(result["error"], "error")
        else:
            flash(result["message"], "success")
    except Exception as e:
        flash(f"Ocurrió un error inesperado: {str(e)}", "error")

    return redirect(url_for("user_management.user_management_list"))


@user_management_bp.route("/restore/<int:user_id>", methods=["POST"])
@login_required
@admin_flag_protected
@check("restore_user")
def user_management_restore(user_id):
    try:
        result = restore_user(user_id)
        if "error" in result:
            flash(result["error"], "error")
        else:
            flash(result["message"], "success")
    except Exception as e:
        flash(f"Ocurrió un error inesperado: {str(e)}", "error")
    return redirect(url_for("user_management.user_management_list"))


@user_management_bp.route("/my_profile", methods=["GET"])
@login_required
@admin_flag_protected
def my_profile():
    user_id = get_user_id(session)
    if not user_id:
        return redirect(url_for("login.login"))
    user_data = get_user_by_id(user_id)
    if not user_data:
        return redirect(url_for("login.login"))

    return render_template("user_management/view_profile.html", user=user_data)
