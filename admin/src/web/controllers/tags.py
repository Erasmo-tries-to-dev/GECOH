from flask import flash, redirect, url_for, Blueprint, request, render_template
from models.tag.__init__ import (
    create_tag as service_create_tag,
    edit_tag as service_edit_tag,
    delete_tag as service_delete_tag,
    get_tag_by_id as service_get_tag_by_id,
    get_paginated_tags as service_get_paginated_tags,
)
from marshmallow import ValidationError
from models.tag.tag_forms import TagForm
from web.handlers.auth.auth import login_required, check, admin_flag_protected

bp = Blueprint("tags", __name__)


@bp.route("/crear", methods=["GET", "POST"])
@login_required
@admin_flag_protected
@check("create_tag")
def create_tag():
    form = TagForm()
    if request.method == "POST":
        try:
            service_create_tag(data=form.get_clean_data())
            flash("✅ Etiqueta creada correctamente", "success")
            return redirect(url_for("tags.get_tags"))
        except ValidationError as er:
            for error in er.messages.values():
                flash(f"❌ {error[0]}", "error")
            return render_template("tag/tag_create.html", form=form)
        except Exception as e:
            flash(f"❌ Error al crear la etiqueta: {str(e)}", "error")
            return render_template("tag/tag_create.html", form=form)

    return render_template("tag/tag_create.html", form=form)


@bp.route("/<int:tag_id>/editar", methods=["GET", "POST"])
@login_required
@admin_flag_protected
@check("edit_tag")
def edit_tag(tag_id):
    tag = service_get_tag_by_id(tag_id)
    if not tag:
        return render_template("error.html", error="Etiqueta no encontrada"), 404

    form = TagForm(obj=tag)

    if request.method == "POST" and form.validate_on_submit():
        try:
            service_edit_tag(tag_id, data=form.get_clean_data())
            flash("✅ Etiqueta actualizada correctamente", "success")
            return redirect(url_for("tags.get_tags"))
        except Exception as e:
            flash(f"❌ Error al actualizar la etiqueta: {str(e)}", "error")
            return render_template("tag/tag_edit.html", form=form, tag=tag)

    return render_template("tag/tag_edit.html", form=form, tag=tag)


@bp.route("/<int:tag_id>", methods=["DELETE"])
@login_required
@admin_flag_protected
@check("delete_tag")
def delete_tag(tag_id):
    try:
        service_delete_tag(tag_id)
        flash("✅ Etiqueta eliminada correctamente", "success")
        return {"message": "success"}, 200
    except Exception as e:
        flash(f"❌ {str(e)}", "error")
        return {"message": "error", "error": str(e)}, 500


@bp.route("/", methods=["GET"])
@login_required
@admin_flag_protected
@check("view_tags")
def get_tags():
    sort_by = request.args.get("sort_by", "name")
    order = request.args.get("order", "asc")
    page = request.args.get("page", 1, type=int)
    deleted = request.args.get("deleted")
    search = request.args.get("search", "")

    result = service_get_paginated_tags(
        page=page,
        per_page=25,
        sort_by=sort_by,
        order=order,
        search=search if search.strip() != "" else None,
    )
    tags = result["items"]
    pagination = result["pagination"]

    if deleted == "true":
        flash("✅ Etiqueta eliminada correctamente", "success")
    elif deleted == "false":
        flash("❌ No se pudo eliminar la etiqueta", "error")

    return render_template(
        "tag/index.html",
        tags=tags,
        pagination=pagination,
        search=search,
        sort_by=sort_by,
        order=order,
    )
