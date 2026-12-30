from flask_jwt_extended import get_jwt_identity
from models.user.user import User
from models.site.site import Site
from sqlalchemy import desc, asc
from database import db
from models.review.review import Review, State, review_schema, reviews_schema
from datetime import timedelta


def create_review(comment, rating, user_id, site_id):
    """
    Create a new review.
    Args:
        comment (str): The comment of the review
        rating (int): The rating of the review
        user_id (int): The ID of the user creating the review
        site_id (int): The ID of the site being reviewed
    Returns:
        dict: The created review in serialized format
    Raises:
        Exception: If an error occurs during creation
    """
    try:
        new_review = Review(
            comment=comment,
            rating=rating,
            user_id=user_id,
            site_id=site_id,
        )
        db.session.add(new_review)
        db.session.commit()
        return review_schema.dump(new_review)
    except Exception as e:
        return {"error": f"{str(e)}"}


def get_review_by_id(review_id):
    """
    Retrieve a review by its ID.
    Args:
        review_id (int): The ID of the review to retrieve
    Returns:
        dict: The review in serialized format
    Raises:
        Exception: If an error occurs during retrieval
    """
    try:
        review = Review.query.get(review_id)
        if review is None:
            return {"error": f"Reseña con id {review_id} no encontrada"}
        return review_schema.dump(review)
    except Exception as e:
        return {"error": f"{str(e)}"}


def approve(review_id):
    """
    Approve a review by its ID.
    Args:
        review_id (int): The ID of the review to approve
    Returns:
        dict: The approved review in serialized format
    Raises:
        Exception: If an error occurs during approval
    """
    try:
        review = Review.query.get(review_id)
        if review is None:
            return {"error": f"Reseña con id {review_id} no encontrada"}
        if __already_checked_the_site(review):
            return {
                "error": "Usuario ya ha aprobado una reseña para este sitio",
                "user": review.user,
                "site": review.site,
            }
        review.state = State.APPROVED
        db.session.commit()
        return review_schema.dump(review)
    except Exception as e:
        return {"error": f"{str(e)}"}


def __already_checked_the_site(review):
    """
    Check if the user has already an approved review for the same site.
    Args:
        review (Review): The review to check
    Returns:
        bool: True if the user has already an approved review for the same site, False otherwise
    """
    existing_approved = Review.query.filter(
        Review.user_id == review.user_id,
        Review.site_id == review.site_id,
        Review.state == State.APPROVED,
        Review.id != review.id,  # excluir esta misma reseña
    ).first()

    return existing_approved is not None


def reject(review_id, rejection_message):
    """
    Reject a review by its ID.
    Args:
        review_id (int): The ID of the review to reject
        rejection_message (str): The message explaining the reason for rejection
    Returns:
        dict: The rejected review in serialized format
    Raises:
        Exception: If an error occurs during rejection
    """
    try:
        review = Review.query.get(review_id)
        if review is None:
            return {"error": f"Reseña con id {review_id} no encontrada"}
        review.state = State.REJECTED
        review.rejection_message = rejection_message
        db.session.commit()
        return review_schema.dump(review)
    except Exception as e:
        return {"error": f"{str(e)}"}


def delete_review_by_id(review_id):
    """
    Delete a review by its ID.
    Args:
        review_id (int): The ID of the review to delete
    Returns:
        dict: Confirmation message of deletion
    Raises:
        Exception: If an error occurs during deletion
    """
    try:
        review = Review.query.get(review_id)
        if review is None:
            return {"error": f"Reseña con id {review_id} no encontrada"}

        db.session.delete(review)
        db.session.commit()
        return {"message": "Reseña eliminada correctamente"}
    except Exception as e:
        db.session.rollback()
        return {"error": f"Error al eliminar la reseña: {str(e)}"}


def get_all_reviews(
    page=1,
    per_page=25,
    sort="created_at",
    order="desc",
    state=None,
    site_id=None,
    rating=None,
    date_from=None,
    date_to=None,
    user_email=None,
):
    """
    Retrieve all reviews with optional filtering, sorting, and pagination.
    Args:
        page (int, optional): The page number for pagination. Defaults to 1.
        per_page (int, optional): The number of reviews per page. Defaults to 25.
        sort (str, optional): The field to sort by. Defaults to "created_at".
        order (str, optional): The order of sorting ("asc" or "desc"). Defaults to "desc".
        state (str, optional): Filter by review state. Defaults to None.
        site_id (int, optional): Filter by site ID. Defaults to None.
        rating (int, optional): Filter by rating. Defaults to None.
        date_from (date, optional): Filter reviews created from this date. Defaults to None.
        date_to (date, optional): Filter reviews created up to this date. Defaults to None.
        user_email (str, optional): Filter by user email (partial match). Defaults to None.
    Returns:
        dict: A dictionary containing the list of reviews and pagination info
    Raises:
        Exception: If an error occurs during retrieval

    """
    try:
        query = Review.query

        # --- Filtros ---
        if state:
            query = query.filter(Review.state == state)
        if site_id:
            query = query.filter(Review.site_id == site_id)
        if rating:
            query = query.filter(Review.rating == rating)
        if date_from:
            query = query.filter(Review.created_at >= date_from)
        if date_to:
            query = query.filter(Review.created_at <= (date_to + timedelta(days=1)))

        if user_email:
            query = query.join(User).filter(User.email.ilike(f"%{user_email}%"))

        order_by = desc(sort) if order == "desc" else asc(sort)
        if sort == "user":
            query = query.join(User).order_by(
                desc(User.email) if order == "desc" else asc(User.email)
            )
        elif sort == "site":
            query = query.join(Site).order_by(
                desc(Site.name) if order == "desc" else asc(Site.name)
            )
        else:
            query = query.order_by(order_by)

        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            "items": reviews_schema.dump(pagination.items),
            "pagination": pagination,
        }

    except Exception as e:
        db.session.rollback()
        return {"error": f"{str(e)}"}


def create_site_review_api(site_id, rating, comment):
    """
    Create a new review for a site.
    Args:
        site_id (int): The ID of the site to review
        rating (int): The rating of the review
        comment (str): The comment of the review
    Returns:
        dict: The created review in serialized format
    Raises:
        Exception: If an error occurs during creation
    """
    try:
        rating = int(rating) if rating is not None else None
        user_id = get_jwt_identity()

        if rating is None or not (1 <= rating <= 5):
            return {
                "error": {
                    "code": "invalid_data",
                    "message": "Invalid input data",
                    "details": {"rating": "Rating must be between 1 and 5."},
                }
            }, 400

        if comment is None:
            return {
                "error": {
                    "code": "invalid_data",
                    "message": "Invalid input data",
                    "details": {"comment": "Comment is required."},
                }
            }, 400

        if not isinstance(comment, str):
            return {
                "error": {
                    "code": "invalid_data",
                    "message": "Invalid input data",
                    "details": {"comment": "Comment must be a string."},
                }
            }, 400

        cleaned_comment = comment.strip()
        length = len(cleaned_comment)

        if length < 20:
            return {
                "error": {
                    "code": "invalid_data",
                    "message": "Invalid input data",
                    "details": {"comment": "Comment must have at least 20 characters."},
                }
            }, 400

        if length > 1000:
            return {
                "error": {
                    "code": "invalid_data",
                    "message": "Invalid input data",
                    "details": {"comment": "Comment cannot exceed 1000 characters."},
                }
            }, 400

        new_review = Review(
            site_id=site_id,
            user_id=user_id,
            rating=rating,
            comment=cleaned_comment,
        )

        db.session.add(new_review)
        db.session.commit()

        return review_schema.dump(new_review), 201

    except AttributeError:
        return {"error": {"code": "not_found", "message": "Site not found"}}, 404

    except Exception:
        db.session.rollback()
        return {
            "error": {"code": "server_error", "message": "An unexpected error ocurred"}
        }, 500


def get_site_review_api(site_id, review_id):
    """
    Retrieve a specific review for a site.
    Args:
        site_id (int): The ID of the site
        review_id (int): The ID of the review to retrieve
    Returns:
        dict: The review in serialized format
    Raises:
        Exception: If an error occurs during retrieval
    """
    try:
        if review_id and review_id <= 0:
            return {
                "error": {
                    "code": "invalid_data",
                    "message": "Invalid input data",
                    "details": {"review_id": "Review ID must be a positive integer."},
                }
            }, 400
        review = Review.query.filter_by(site_id=site_id, id=review_id).first()
        if not review:
            return {"error": {"code": "not_found", "message": "Review not found"}}, 404

        return review_schema.dump(review), 200
    except AttributeError:
        return {"error": {"code": "not_found", "message": "Site not found"}}, 404
    except Exception as e:
        return {
            "error": {"code": "server_error", "message": "An unexpected error ocurred"}
        }, 500


def get_user_review_api(site_id, user_id):
    """
    Retrieve the approved review of a user for a specific site.
    Args:
        site_id (int): The ID of the site
        user_id (int): The ID of the user
    Returns:
        dict: The review in serialized format
    Raises:
        Exception: If an error occurs during retrieval

    """
    try:
        # Verificar si el sitio existe
        site = Site.query.get(site_id)
        if not site:
            return {"error": {"code": "not_found", "message": "Site not found"}}, 404

        # Buscar la review aprobada del usuario
        review = Review.query.filter(
            Review.site_id == site_id,
            Review.user_id == user_id,
            Review.state == State.APPROVED,
        ).first()

        if not review:
            return {"error": {"code": "not_found", "message": "Review not found"}}, 404

        return review_schema.dump(review), 200

    except Exception:
        return {
            "error": {"code": "server_error", "message": "An unexpected error occurred"}
        }, 500


def get_site_reviews_api(site_id, per_page, page=1):
    """
    Retrieve approved reviews for a specific site with pagination.
    Args:
        site_id (int): The ID of the site
        per_page (int): The number of reviews per page
        page (int, optional): The page number for pagination. Defaults to 1.
    Returns:
        dict: A dictionary containing the list of reviews and pagination info
    Raises:
        Exception: If an error occurs during retrieval
    """
    try:
        reviews_query = Review.query.filter_by(site_id=site_id)
        reviews_query = reviews_query.filter(Review.state == State.APPROVED)

        paginated_reviews = reviews_query.paginate(page=page, per_page=per_page)

        reviews_data = reviews_schema.dump(paginated_reviews.items)

        return {
            "data": reviews_data,
            "meta": {
                "page": paginated_reviews.page,
                "per_page": paginated_reviews.per_page,
                "total": paginated_reviews.total,
            },
        }, 200
    except AttributeError:
        return {"error": {"code": "not_found", "message": "Site not found"}}, 404
    except Exception as e:
        return {
            "error": {
                "code": "server_error",
                "message": "An unexpected error ocurred",
                "internal": str(e),
            }
        }, 500


def get_user_reviews(user_id):
    """
    Retrieve all reviews made by a specific user.
    Args:
        user_id (int): The ID of the user
    Returns:
        list: A list of reviews in serialized format
    Raises:
        Exception: If an error occurs during retrieval

    """
    reviews_query = Review.query.filter_by(user_id=user_id)
    reviews_data = reviews_schema.dump(reviews_query)
    return reviews_data


def get_user_reviews_api(page, per_page, sort):
    """
    Retrieve reviews made by the authenticated user with pagination and sorting.
    Args:
        page (int): The page number for pagination
        per_page (int): The number of reviews per page
        sort (str): The sorting order ("asc" or "desc")
    Returns:
        dict: A dictionary containing the list of reviews and pagination info
    Raises:
        Exception: If an error occurs during retrieval

    """
    from models.site import get_site_by_name

    try:
        user_id = get_jwt_identity()
        sort_column = (
            Review.created_at.desc() if sort == "desc" else Review.created_at.asc()
        )

        # Orderna las reviews por fecha de creacion descendente
        user_reviews_query = (
            db.session.query(Review)
            .join(Review.site)
            .filter(Review.user_id == user_id, Site.visible == True)
            .order_by(sort_column)
            .paginate(page=page, per_page=per_page, error_out=False)
        )

        reviews = reviews_schema.dump(user_reviews_query.items)
        total_reviews = user_reviews_query.total

        # Necesario para poder mostrar los sitios junto con las reviews en el frontend
        reviewsAndSites = []

        for r in reviews:
            reviewsAndSites.append(
                {
                    "site_id": r["site"]["id"],
                    "site": get_site_by_name(r["site"]["name"]),
                    "rating": r["rating"],
                    "comment": f"{r['comment'][:50]}...",
                    "created_at": r["created_at"],
                    "state": r["state_es"],
                }
            )

        return {
            "data": reviewsAndSites,
            "meta": {
                "page": page,
                "per_page": per_page,
                "total": total_reviews,
            },
        }, 200
    except Exception as e:
        return {
            "error": {"code": "server_error", "message": "An unexpected error ocurred"}
        }, 500


def delete_site_review_api(site_id, review_id):
    """
    Delete a specific review for a site.
    Args:
        site_id (int): The ID of the site
        review_id (int): The ID of the review to delete
    Returns:
        dict: Confirmation message of deletion
    Raises:
        Exception: If an error occurs during deletion

    """
    try:
        review = Review.query.filter_by(site_id=site_id, id=review_id).first()
        if not review:
            return {"error": {"code": "not_found", "message": "Review not found"}}, 404

        db.session.delete(review)
        db.session.commit()

        return "", 204
    except AttributeError:
        return {"error": {"code": "not_found", "message": "Site not found"}}, 404
    except Exception as e:
        db.session.rollback()
        return {
            "error": {"code": "server_error", "message": "An unexpected error ocurred"}
        }, 500


def edit_site_review_api(site_id, review_id, rating, comment):
    """
    Edit a specific review for a site.
    Args:
        site_id (int): The ID of the site
        review_id (int): The ID of the review to edit
        rating (int): The new rating of the review
        comment (str): The new comment of the review
    Returns:
        dict: The edited review in serialized format
    Raises:
        Exception: If an error occurs during editing

    """
    try:
        # Buscar review existente
        review = Review.query.filter_by(site_id=site_id, id=review_id).first()
        if not review:
            return {"error": {"code": "not_found", "message": "Review not found"}}, 404

        # Validar rating
        rating = int(rating) if rating is not None else None
        if rating is None or not (1 <= rating <= 5):
            return {
                "error": {
                    "code": "invalid_data",
                    "message": "Invalid input data",
                    "details": {"rating": "Rating must be between 1 and 5."},
                }
            }, 400

        # Validar comment
        if comment is None:
            return {
                "error": {
                    "code": "invalid_data",
                    "message": "Invalid input data",
                    "details": {"comment": "Comment is required."},
                }
            }, 400

        if not isinstance(comment, str):
            return {
                "error": {
                    "code": "invalid_data",
                    "message": "Invalid input data",
                    "details": {"comment": "Comment must be a string."},
                }
            }, 400

        cleaned_comment = comment.strip()
        length = len(cleaned_comment)

        if length < 20:
            return {
                "error": {
                    "code": "invalid_data",
                    "message": "Invalid input data",
                    "details": {"comment": "Comment must have at least 20 characters."},
                }
            }, 400

        if length > 1000:
            return {
                "error": {
                    "code": "invalid_data",
                    "message": "Invalid input data",
                    "details": {"comment": "Comment cannot exceed 1000 characters."},
                }
            }, 400

        # Guardar cambios
        review.rating = rating
        review.comment = cleaned_comment
        review.state = State.PENDING  # Se resetea el estado
        db.session.commit()

        return review_schema.dump(review), 200

    except Exception:
        db.session.rollback()
        return {
            "error": {"code": "server_error", "message": "An unexpected error ocurred"}
        }, 500
