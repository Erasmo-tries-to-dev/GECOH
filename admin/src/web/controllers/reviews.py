from flask import Blueprint, request, render_template, redirect, url_for, flash
from models.review.review import Review, ReviewSchema
from models.review import (
    get_review_by_id,
    approve,
    reject,
    get_all_reviews,
    delete_review_by_id,
)
from web.handlers.auth.auth import login_required, check
from models.review.review_forms import ReviewFilterForm

bp = Blueprint("reseñas", __name__)


@bp.route("/", methods=["GET"])
@login_required
@check("view_reviews")
def get_reviews():
    """
    Renders the review list page, handling filtering, sorting, and pagination.
    Defaults to showing 'Pending' reviews if no state filter is provided.
    """
    filter_form = ReviewFilterForm(formdata=request.args)

    page = request.args.get("page", 1, type=int)
    sort = request.args.get("sort", "created_at")
    order = request.args.get("order", "desc")

    result = get_all_reviews(
        page=page,
        sort=sort,
        order=order,
        state=filter_form.state.data,
        site_id=filter_form.site_id.data or None,
        rating=filter_form.rating.data or None,
        date_from=filter_form.date_from.data or None,
        date_to=filter_form.date_to.data or None,
        user_email=filter_form.user_email.data or None,
    )

    if "error" in result:
        return render_template("error.html", error=result["error"]), 500

    return render_template(
        "review/reviews.html",
        reviews=result["items"],
        pagination=result["pagination"],
        filter_form=filter_form,
    )


@bp.route("/<int:review_id>/aprobar", methods=["POST"])
@login_required
@check("approve_review")
def approve_review(review_id):
    """
    Approves a specific review.
    """
    result = approve(review_id)
    if "error" in result:
        if result["error"] == "Usuario ya ha aprobado una reseña para este sitio":
            user_email = result["user"].email
            site_name = result["site"].name

            flash(
                f"El usuario con email: «{user_email}» ya tiene una reseña aprobada en el sitio «{site_name}». "
                "Debes eliminar el comentario actual del Usuario en el Sitio Histórico.",
                "warning",
            )
            return redirect(url_for("reseñas.get_reviews", **request.args))

        flash(result["error"], "danger")
    else:
        flash("Reseña aprobada con exito", "success")
    return redirect(url_for("reseñas.get_reviews", **request.args))


@bp.route("/<int:review_id>/rechazar", methods=["POST"])
@login_required
@check("reject_review")
def reject_review(review_id):
    """
    Rejects a specific review, requiring a rejection message.
    """
    rejection_message = request.form.get("rejection_message")
    if not rejection_message:
        flash("Rejection reason is required.", "danger")
        return redirect(url_for("reseñas.get_reviews", **request.args))

    result = reject(review_id, rejection_message)
    if "error" in result:
        flash(result["error"], "danger")
    else:
        flash("Reseña rechazada con exito.", "success")
    return redirect(url_for("reseñas.get_reviews", **request.args))


@bp.route("/<int:review_id>/borrar", methods=["POST"])
@login_required
@check("delete_review")
def delete_review(review_id):
    """
    Deletes a specific review.
    """
    result = delete_review_by_id(review_id)

    if "error" in result:
        flash(result["error"], "danger")
    else:
        flash(result["message"], "success")

    return redirect(url_for("reseñas.get_reviews", **request.args))
