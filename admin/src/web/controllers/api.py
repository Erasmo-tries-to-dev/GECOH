import json
import requests
from flask import Blueprint, current_app, jsonify, redirect, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required

from models.city import get_all_cities
from models.flag import get_flag_by_name
from models.review import (
    create_site_review_api,
    delete_site_review_api,
    edit_site_review_api,
    get_site_review_api,
    get_site_reviews_api,
    get_user_review_api,
    get_user_reviews_api,
)
from models.site import (
    clear_favorite_site_api,
    create_site_api,
    get_favorite_sites_api,
    get_site_api,
    get_sites_filter_api,
    set_favorite_site,
)
from models.state import get_all_states
from models.tag import get_all_tags
from models.user import (
    check_user,
    create_public_user,
    get_user_by_id,
    is_site_favorite,
)
from web.config import TOKEN_EXPIRATION_MINUTES
from web.handlers.auth.auth import check_portal_maintenance, check_reviews_enabled

api_bp = Blueprint("api", __name__, url_prefix="/api")


def get_google_provider_cfg():
    return requests.get(current_app.config.get("OAUTH_DISCOVERY_URL")).json()


@api_bp.route("/home", methods=["GET"])
@check_portal_maintenance
def api_home():
    return jsonify(message="Welcome to the API Home"), 200


@api_bp.route("/login")
@check_portal_maintenance
def login():
    redirect_url = request.args.get("redirect_url")
    oauth_client = current_app.oauth_client

    # Modo demo local: si no hay Google OAuth configurado, loguea un usuario demo
    if not oauth_client:
        user = create_public_user(
            email="demo@portal.local",
            unique_id="demo-local-user",
            name="Usuario Demo",
            picture="",
        )
        if "error" in user:
            front_end_url = current_app.config.get("FRONT_END_URL")
            return redirect(f"{front_end_url}/?error={user['error']}")

        access_token = create_access_token(identity=user["id"])
        if not redirect_url:
            redirect_url = current_app.config.get("FRONT_END_URL")

        separator = "&" if "?" in redirect_url else "?"
        return redirect(
            f"{redirect_url}{separator}access_token={access_token}&user_id={user['id']}"
        )

    google_provider_cfg = get_google_provider_cfg()
    authorization_endpoint = google_provider_cfg["authorization_endpoint"]

    BACK_END_URL = current_app.config.get("BACK_END_URL")
    redirect_uri = f"{BACK_END_URL}/api/login/callback"

    # Request OAuth agregando el parámetro `state`
    request_uri = oauth_client.prepare_request_uri(
        authorization_endpoint,
        redirect_uri=redirect_uri,
        scope=["openid", "email", "profile"],
        state=redirect_url,  # guarda la URL original del frontend
    )

    return redirect(request_uri)


@api_bp.route("/login/callback")
@check_portal_maintenance
def callback():
    oauth_client = current_app.oauth_client
    if not oauth_client:
        front_end_url = current_app.config.get("FRONT_END_URL")
        return redirect(f"{front_end_url}/?error=oauth_not_configured")

    google_provider_cfg = get_google_provider_cfg()
    token_endpoint = google_provider_cfg["token_endpoint"]
    code = request.args.get("code")
    error = request.args.get("error")
    if error:
        front_end_url = current_app.config.get("FRONT_END_URL")
        return redirect(f"{front_end_url}/?error={error}")

    # Recupera la URL original del frontend desde `state`
    redirect_url = request.args.get("state")

    # Intercambia el código por token
    token_url, headers, body = oauth_client.prepare_token_request(
        token_endpoint,
        authorization_response=request.url,
        redirect_url=request.base_url,
        code=code,
    )
    token_response = requests.post(
        token_url,
        headers=headers,
        data=body,
        auth=(
            current_app.config.get("OAUTH_CLIENT_ID"),
            current_app.config.get("OAUTH_CLIENT_SECRET"),
        ),
    )
    oauth_client.parse_request_body_response(json.dumps(token_response.json()))

    # Obtener datos del usuario
    userinfo_endpoint = google_provider_cfg["userinfo_endpoint"]
    uri, headers, body = oauth_client.add_token(userinfo_endpoint)
    userinfo_response = requests.get(uri, headers=headers, data=body)

    if userinfo_response.json().get("email_verified"):
        unique_id = userinfo_response.json()["sub"]
        users_email = userinfo_response.json()["email"]
        picture = userinfo_response.json()["picture"]
        name = userinfo_response.json()["given_name"]
        surname = userinfo_response.json()["family_name"]
        users_name = f"{name} {surname}"

        user = create_public_user(
            email=users_email,
            unique_id=unique_id,
            name=users_name,
            picture=picture,
        )

        if "error" in user:
            front_end_url = current_app.config.get("FRONT_END_URL")
            return redirect(f"{front_end_url}/?error={user['error']}")

        access_token = create_access_token(identity=user["id"])

        # Si no vino redirect_url, volver al home del frontend
        if not redirect_url:
            redirect_url = current_app.config.get("FRONT_END_URL")

        # Agregar token al redirect final
        separator = "&" if "?" in redirect_url else "?"
        redirect_url = (
            f"{redirect_url}{separator}access_token={access_token}&user_id={user['id']}"
        )

        return redirect(redirect_url)

    else:
        front_end_url = current_app.config.get("FRONT_END_URL")
        return redirect(f"{front_end_url}/?error=invalid_token")


@api_bp.route("/sites", methods=["GET"])
@check_portal_maintenance
@jwt_required(optional=True)
def api_get_sites():
    name = request.args.get("name")
    description = request.args.get("description")
    city = request.args.get("city")
    province = request.args.get("province")
    year_from = request.args.get("year_from")
    year_to = request.args.get("year_to")
    order_by = request.args.get("order_by", "name")
    order = request.args.get("order")
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lng", type=float)
    radius = request.args.get("radius", type=float)
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 9, type=int)
    is_favorite = request.args.get("is_favorite", type=bool)
    id_user = get_jwt_identity()

    # Convierte el list de tags de un solo string con comas a una lista
    tags = []
    for t in request.args.getlist("tags"):
        tags.extend(t.split(","))
    # Limpiar posibles strings vacíos si request.args.getlist("tags") estaba vacío
    tags = [t.strip() for t in tags if t.strip()]

    res_sites, status_code = get_sites_filter_api(
        name=name,
        description=description,
        city=city,
        province=province,
        year_from=year_from,
        year_to=year_to,
        tags=tags,
        order_by=order_by,
        order=order,
        lat=lat,
        lon=lon,
        radius=radius,
        page=page,
        per_page=per_page,
        is_favorite=is_favorite,
        id_user=id_user,
    )
    return jsonify(res_sites), status_code


@api_bp.route("/sites", methods=["POST"])
@jwt_required()
@check_portal_maintenance
def api_create_site():
    data = request.get_json()

    name = data.get("name")
    short_description = data.get("short_description")
    description = data.get("description")
    city = data.get("city")
    province = data.get("province")
    country = data.get("country")
    lat = data.get("lat")
    lon = data.get("lon")
    tags = data.get("tags", [])
    state_of_conservation = data.get("state_of_conservation")
    id_creator = get_jwt_identity()

    res_site, status_code = create_site_api(
        name=name,
        short_description=short_description,
        description=description,
        city=city,
        province=province,
        country=country,
        lat=lat,
        lon=lon,
        tags=tags,
        state_of_conservation=state_of_conservation,
        id_creator=id_creator,
    )
    return jsonify(res_site), status_code


@api_bp.route("/sites/<int:site_id>", methods=["GET"])
@check_portal_maintenance
def api_get_site(site_id):
    site, status_code = get_site_api(site_id)

    return jsonify(site), status_code


@api_bp.route("/auth", methods=["POST"])
@check_portal_maintenance
def api_auth():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    user = check_user(email, password)

    if user:
        access_token = create_access_token(identity=int(user.id))
        return (
            jsonify(
                access_token=access_token, expires_in=(TOKEN_EXPIRATION_MINUTES * 60)
            ),
            200,
        )
    else:
        return (
            jsonify(code="invalid_credentials", message="Credenciales invalidas"),
            401,
        )


@api_bp.route("/auth/me", methods=["GET"])
@jwt_required()
@check_portal_maintenance
def api_get_current_user():
    user_id = get_jwt_identity()
    userData = get_user_by_id(user_id)
    userDataTrimmed = {
        "id": userData["id"],
        "name": userData["name"],
        "surname": userData["surname"],
        "email": userData["email"],
        "created_at": userData["created_at"],
        "picture": userData["picture"],
    }
    return jsonify(userDataTrimmed), 200


@api_bp.route("/sites/<int:site_id>/reviews", methods=["GET"])
@check_portal_maintenance
def api_get_site_reviews(site_id):
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    res_reviews, status_code = get_site_reviews_api(
        site_id=site_id,
        page=page,
        per_page=per_page,
    )
    return jsonify(res_reviews), status_code


@api_bp.route("/sites/<int:site_id>/reviews", methods=["POST"])
@jwt_required()
@check_portal_maintenance
@check_reviews_enabled
def api_create_site_review(site_id):
    data = request.get_json()
    rating = data.get("rating")
    comment = data.get("comment")

    res_review, status_code = create_site_review_api(
        site_id=int(site_id),
        rating=rating,
        comment=comment,
    )
    return jsonify(res_review), status_code


@api_bp.route("/sites/<int:site_id>/reviews/<int:review_id>", methods=["GET"])
@jwt_required()
@check_portal_maintenance
def api_get_site_review(site_id, review_id):
    res_review, status_code = get_site_review_api(
        site_id=site_id,
        review_id=review_id,
    )
    return jsonify(res_review), status_code


@api_bp.route("/sites/<int:site_id>/user-review", methods=["GET"])
@jwt_required()
@check_portal_maintenance
def api_get_user_site_review(site_id):
    user_id = get_jwt_identity()

    res_review, status_code = get_user_review_api(site_id=site_id, user_id=user_id)

    return jsonify(res_review), status_code


@api_bp.route("/sites/<int:site_id>/reviews/<int:review_id>", methods=["DELETE"])
@jwt_required()
@check_portal_maintenance
@check_reviews_enabled
def api_delete_site_review(site_id, review_id):
    res_review, status_code = delete_site_review_api(
        site_id=site_id,
        review_id=review_id,
    )
    return jsonify(res_review), status_code


# EDITAR REVIEW
@api_bp.route("/sites/<int:site_identity>/reviews/<int:review_id>", methods=["PUT"])
@jwt_required()
@check_portal_maintenance
@check_reviews_enabled
def api_edit_site_review(site_identity, review_id):
    data = request.get_json()
    rating = data.get("rating")
    comment = data.get("comment")

    res_review, status_code = edit_site_review_api(
        site_id=int(site_identity),
        review_id=review_id,
        rating=rating,
        comment=comment,
    )
    return jsonify(res_review), status_code


@api_bp.route("/sites/<int:site_id>/is_favorite", methods=["GET", "OPTIONS"])
@jwt_required(optional=True)
@check_portal_maintenance
def api_is_site_favorite(site_id):
    """
    Verifica si el sitio es favorito del usuario autenticado.
    Si no hay token, devuelve is_favorite=False (no rompe la vista pública).
    """
    # Manejo preflight
    if request.method == "OPTIONS":
        return jsonify({"ok": True}), 200

    try:
        current_user_id = get_jwt_identity()

        # Si no está autenticado, devolver simplemente que no es favorito
        if current_user_id is None:
            return jsonify({"is_favorite": False}), 200

        is_favorite = is_site_favorite(site_id, current_user_id)
        return jsonify({"is_favorite": is_favorite}), 200

    except Exception as e:
        return (
            jsonify({"error": "Could not verify favorite status", "details": str(e)}),
            500,
        )


@api_bp.route("/sites/<int:site_id>/favorite", methods=["PUT"])
@jwt_required()
@check_portal_maintenance
def api_toggle_favorite_site(site_id):
    res_favorite, status_code = set_favorite_site(site_id=site_id)
    return jsonify(res_favorite), status_code


@api_bp.route("/sites/<int:site_id>/favorite", methods=["DELETE"])
@jwt_required()
@check_portal_maintenance
def api_clear_favorite_sites(site_id):
    res_clear, status_code = clear_favorite_site_api(site_id=site_id)
    return jsonify(res_clear), status_code


@api_bp.route("/me/favorites", methods=["GET"])
@jwt_required()
@check_portal_maintenance
def api_get_favorite_sites():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 25, type=int)
    sort = request.args.get("sort", "asc")
    res_favorites, status_code = get_favorite_sites_api(
        sort=sort,
        page=page,
        per_page=per_page,
    )
    return jsonify(res_favorites), status_code


@api_bp.route("/me/reviews", methods=["GET"])
@jwt_required()
def api_get_user_reviews():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 25, type=int)
    sort = request.args.get("sort", "asc")

    userReviews, status_code = get_user_reviews_api(
        page=page, per_page=per_page, sort=sort
    )
    return jsonify(userReviews), status_code


@api_bp.route("/me/profiledata", methods=["GET"])
@jwt_required()
def api_get_profile_data():
    user_id = get_jwt_identity()
    userData = get_user_by_id(user_id)
    userDataTrimmed = {
        "name": userData["name"],
        "surname": userData["surname"],
        "email": userData["email"],
        "created_at": userData["created_at"],
        "picture": userData["picture"],
    }
    return jsonify(userDataTrimmed), 200


@api_bp.route("/sites/most-visited", methods=["GET"])
@check_portal_maintenance
def api_get_most_visited_sites():
    res_sites, status_code = get_sites_filter_api(
        page=1,
        per_page=4,
    )
    return jsonify(res_sites), status_code


@api_bp.route("/sites/recently-added", methods=["GET"])
@check_portal_maintenance
def api_get_recently_added_sites():
    res_sites, status_code = get_sites_filter_api(
        order_by="created_at",
        page=1,
        per_page=4,
    )
    return jsonify(res_sites), status_code


@api_bp.route("/sites/top-rated", methods=["GET"])
@check_portal_maintenance
def api_get_top_rated_sites():
    res_sites, status_code = get_sites_filter_api(
        order_by="average_rating",
        page=1,
        per_page=4,
    )
    return jsonify(res_sites), status_code


@api_bp.route("/flags/reviews-enabled", methods=["GET"])
@check_portal_maintenance
def api_get_reviews_flag_status():
    reviews_flag = get_flag_by_name("Modo reseñas activadas")

    if not reviews_flag:
        return jsonify({"enabled": True, "message": ""}), 200

    return (
        jsonify(
            {
                "enabled": bool(reviews_flag["state"]),
                "message": reviews_flag.get("message", ""),
            }
        ),
        200,
    )


@api_bp.route("/tags")
@check_portal_maintenance
def api_get_tags():
    tags = get_all_tags()
    return jsonify(tags), 200


@api_bp.route("/cities")
@check_portal_maintenance
def api_get_cities():
    cities = get_all_cities()
    return jsonify(cities), 200


@api_bp.route("/states")
@check_portal_maintenance
def api_get_states():
    states = get_all_states()
    return jsonify(states), 200
