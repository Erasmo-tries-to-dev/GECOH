from flask import Blueprint, session, Response
import csv
import io
from datetime import datetime
from models.city import create_city, set_state
from models.history.history_form import HistoryFilter
from models.site import (
    get_site_by_id,
    get_site_with_images,
    create_site,
    delete_site_by_id,
    get_filters_sites,
    edit_site_data,
    get_sites_for_export,
    Condition,
)
from flask import render_template, request, redirect, url_for, flash
from models.site.site_forms import SiteForm, SiteFilterForm
from web.handlers.auth.auth import login_required, check
from web.handlers.auth.auth import admin_flag_protected
from models.history import (
    get_filtered_history,
    get_history_by_site,
    create_history,
    get_names_by_site,
    filter_history,
)

bp = Blueprint("sites", __name__)


@bp.route("/", methods=["GET"])
@login_required
@admin_flag_protected
@check("view_sites")
def get_sites():
    filter = SiteFilterForm(formdata=request.args)
    page = request.args.get("page", 1, type=int)
    str_id_tag = request.args.get("tags-form")
    if str_id_tag:
        filter.tags.data = str_id_tag.split(",")
    if filter.validate() and any(value is not None for value in filter.data.values()):
        sites = get_filters_sites(
            search=filter.search.data,
            name=filter.name.data,
            id_city=filter.id_city.data if filter.id_city.data != -1 else None,
            id_state=filter.id_state.data if filter.id_state.data != -1 else None,
            id_category=(
                filter.id_category.data if filter.id_category.data != -1 else None
            ),
            tags=filter.tags.data,
            created_from=filter.created_from.data,
            created_to=filter.created_to.data,
            condition=filter.condition.data if filter.condition.data != "" else None,
            visible=filter.visible.data if filter.visible.data != "" else None,
            page=page,
            sort=request.args.get("sort"),
            sort_order=request.args.get("order", "asc"),
        )
    else:
        sites = get_filters_sites(
            page=page,
            sort=request.args.get("sort"),
            sort_order=request.args.get("order", "asc"),
        )
    return render_template(
        "site/sites.html",
        sites=sites["items"],
        filter=filter,
        page=page,
        total_pages=sites["total_pages"],
        sort=request.args.get("sort"),
        order=request.args.get("order", "asc"),
    )


@bp.route("/editar/<int:site_id>", methods=["GET", "POST"])
@admin_flag_protected
@login_required
@check("edit_site")
def edit_site(site_id):
    site = get_site_with_images(site_id)
    if not site:
        return render_template("error.html", error="Site not found"), 404

    form = SiteForm()
    if request.method == "GET":
        form.process(data=site)
        form.id_city.data = str(site["id_city"])
        form.condition.data = str(Condition(site["condition"]).name)
        form.id_category.data = site["id_category"]

    str_id_tag = request.form.get("tags-form")
    if str_id_tag:
        form.tags.data = str_id_tag.split(",")

    if request.method == "POST":
        if not form.data.get("id_city").isdigit():
            city = create_city(form.data.get("id_city"), form.data.get("id_state"))
            form.id_city.data = int(city["id"])
        else:
            form.id_city.data = int(form.data.get("id_city"))
            set_state(form.data.get("id_city"), form.data.get("id_state"))
        if form.validate():
            try:
                edit_site_data(
                    data=form.data,
                    site_id=site_id,
                    form_data=request.form,
                    files=request.files,
                )

                flash("El sitio actualizado correctamente", "success")
            except Exception as e:
                flash(f"Error al actualizar el sitio: {str(e)}", "error")
                return render_template("error.html", error=str(e)), 500

            return redirect(url_for("sites.edit_site", site_id=site_id))

    filterHistory = HistoryFilter(formdata=request.args, site_id=site_id)
    page_history = request.args.get("page_history", 1, type=int)

    if filterHistory.validate():
        history = get_filtered_history(
            siteID=site_id,
            user=filterHistory.users.data,
            action=filterHistory.action.data,
            dateTo=filterHistory.date_to.data,
            dateFrom=filterHistory.date_from.data,
            page=page_history,
        )
    else:
        history = get_filtered_history(page=page_history)

    show_history = request.args.get("show_history", "false").lower() == "true"

    return render_template(
        "site/site_edit.html",
        form=form,
        site=site,
        history=history["items"],
        filter=filterHistory,
        show_history=show_history,
        page_history=page_history,
        total_pages_history=history["total_pages"],
    )


@bp.route("/crear/", methods=["POST", "GET"])
@login_required
@admin_flag_protected
@check("create_site")
def new_site():
    form = SiteForm()
    if request.method == "POST":
        str_id_tag = request.form.get("tags-form")
        if str_id_tag:
            form.tags.data = str_id_tag.split(",")
        if not form.data.get("id_city").isdigit():
            city = create_city(form.data.get("id_city"), form.data.get("id_state"))
            form.id_city.data = int(city["id"])
        else:
            form.id_city.data = int(form.data.get("id_city"))
            set_state(form.data.get("id_city"), form.data.get("id_state"))
        if form.validate():
            try:
                copy_data_form = form.data.copy()
                id_creator = session.get("user_id")
                copy_data_form["id_creator"] = id_creator
                site = create_site(
                    data=copy_data_form, form_data=request.form, files=request.files
                )
                flash("¡El sitio se ha creado correctamente!", "success")
                try:
                    create_history(
                        data={
                            "id_user": id_creator,
                            "id_site": site["id"],
                            "operation": "CREATE",
                        }
                    )
                except Exception as e:
                    print(f"Error creando historial para sitio {site['id']}: {e}")
            except Exception as e:
                flash(f"Error al crear el sitio: {str(e)}", "error")
                return render_template("site/site_create.html", form=form), 500
            return redirect(url_for("sites.get_sites"))
    return render_template("site/site_create.html", form=form)


@bp.route("/<int:site_id>", methods=["DELETE"])
@login_required
@admin_flag_protected
@check("delete_site")
def delete_site(site_id):
    try:
        delete_site_by_id(site_id)
        flash("¡El sitio se ha eliminado correctamente!", "success")
        create_history(
            data={
                "id_user": session.get("user_id"),
                "id_site": site_id,
                "operation": "DELETE",
            }
        )
    except Exception as e:
        return {"error": str(e)}, 500

    return {"message": "Site deleted successfully"}, 200


@bp.route("/exportar", methods=["GET"])
@login_required
@admin_flag_protected
@check("export_csv")
def export_sites():
    filter = SiteFilterForm(request.args)

    str_id_tag = request.args.get("tags-form")
    if str_id_tag:
        filter.tags.data = str_id_tag.split(",")

    if filter.validate() and any(value is not None for value in filter.data.values()):
        export_data = get_sites_for_export(
            search=filter.search.data,
            name=filter.name.data,
            id_city=filter.id_city.data if filter.id_city.data != -1 else None,
            id_state=filter.id_state.data if filter.id_state.data != -1 else None,
            id_category=(
                filter.id_category.data if filter.id_category.data != -1 else None
            ),
            tags=filter.tags.data,
            created_from=filter.created_from.data,
            created_to=filter.created_to.data,
            visible=filter.visible.data if filter.visible.data != "" else None,
            sort=request.args.get("sort"),
            sort_order=request.args.get("order", "asc"),
        )
    else:
        export_data = get_sites_for_export(
            sort=request.args.get("sort"),
            sort_order=request.args.get("order", "asc"),
        )

    if not export_data:
        flash("No hay datos para exportar con los filtros aplicados.", "warning")
        return redirect(url_for("sites.get_sites"))

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(
        [
            "ID",
            "Nombre",
            "Descripción breve",
            "Ciudad",
            "Provincia",
            "Estado de conservación",
            "Fecha de registro",
            "Latitud",
            "Longitud",
            "Tags",
        ]
    )

    for site in export_data:
        writer.writerow(
            [
                site["id"],
                site["name"],
                site["des_short"],
                site["city"],
                site["state"],
                site["condition"],
                site["register_date"],
                site["lat"],
                site["lon"],
                site["tags"],
            ]
        )

    output.seek(0)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    filename = f"sitios_{timestamp}.csv"

    return Response(
        output.getvalue().encode("utf-8-sig"),
        mimetype="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f"attachment;filename={filename}",
            "Content-Type": "text/csv; charset=utf-8",
        },
    )
