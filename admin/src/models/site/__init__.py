from flask import session
from flask_jwt_extended import get_jwt_identity
from geoalchemy2 import WKTElement
from geoalchemy2.shape import to_shape
from sqlalchemy import or_

from database import db
from models import favorite_sites
from models.category import Category
from models.city import City, create_city
from models.image import create_image, delete_image, get_images_by_site
from models.image.image import Image, images_schema
from models.review import Review, review_schema
from models.review import State as ReviewState
from models.site.site import Condition, Site, SiteSchema
from models.state.state import State
from models.tag.tag import Tag
from models.user import get_user_by_id_query

site_schema = SiteSchema()
sites_schema = SiteSchema(many=True)


def get_all_sites(limit=None):
    """
    Retrieve all sites from the database.
    Args:
        limit (int, optional): Maximum number of sites to retrieve. Defaults to None.
    Returns:
        list: A list of all sites in serialized format
    """
    sites = Site.query.all()
    if limit:
        sites = sites[:limit]
    return sites_schema.dump(sites)


def get_filters_sites(
    search=None,
    name=None,
    id_city=None,
    id_state=None,
    id_category=None,
    created_from=None,
    created_to=None,
    condition=None,
    visible=None,
    page=None,
    tags=None,
    sort=None,
    sort_order=None,
):
    """
    Retrieve sites based on various filters.
    Args:
        search (str, optional): Search term for name or short description.
        name (str, optional): Filter by site name.
        id_city (int, optional): Filter by city ID.
        id_state (int, optional): Filter by state ID.
        id_category (int, optional): Filter by category ID.
        created_from (int, optional): Filter by opening year from.
        created_to (int, optional): Filter by opening year to.
        condition (str, optional): Filter by condition (e.g., 'GOOD', 'REGULAR', 'BAD').
        visible (bool, optional): Filter by visibility.
        page (int, optional): Page number for pagination.
        tags (list, optional): List of tag IDs to filter by.
        sort (str, optional): Field to sort by.
        sort_order (str, optional): Sort order ('asc' or 'desc').
    Returns:
        dict: A dictionary containing filtered sites and total pages
    """
    PAGINACION = 25
    query = Site.query
    query = query.filter(Site.deleted_at.is_(None))
    if search:
        query = query.filter(
            (Site.name.ilike(f"%{search}%")) | (Site.des_short.ilike(f"%{search}%"))
        )
    if name:
        query = query.filter(Site.name.ilike(f"%{name}%"))
    if id_city:
        query = query.filter(Site.id_city == id_city)
    if id_state:
        query = query.join(Site.city).filter(Site.city.has(state_id=id_state))
    if id_category:
        query = query.filter(Site.id_category == id_category)
    if created_from:
        query = query.filter(Site.opening_year >= created_from)
    if created_to:
        query = query.filter(Site.opening_year <= created_to)
    if visible is not None:
        query = query.filter(Site.visible == visible)
    if condition:
        query = query.filter(Site.condition == condition)
    if tags:
        for id_tag in tags:
            query = query.filter(Site.tags.any(Tag.id == id_tag))
    if sort:
        if sort == "city":
            sort = "id_city"
        sort_col = getattr(Site, sort, None)
        order_expression = sort_col.desc() if sort_order == "desc" else sort_col.asc()
        query = query.order_by(order_expression)

    if page:
        query = query.paginate(page=page, per_page=PAGINACION, error_out=False)
        sites = query.items
        total_pages = query.pages
    else:
        sites = query.all()
        total_pages = 1

    return {"items": sites_schema.dump(sites), "total_pages": total_pages}


def get_site_by_id(site_id):
    """
    Retrieve a site by its ID.
    Args:
        site_id (int): The ID of the site to retrieve
    Returns:
        dict: The site serialized as a dictionary
    """
    site = Site.query.get(site_id)
    return site_schema.dump(site)


def get_site_by_name(site_name):
    """
    Retrieve a site by its name.
    Args:
        site_name (str): The name of the site to retrieve
    Returns:
        dict: The site serialized as a dictionary
    """
    site = Site.query.filter_by(name=site_name).first()
    return site_schema.dump(site)


def _normalize_tags(data):
    """
    Normalize the tags field in the input data.
    Args:
        data (dict): The input data containing the tags field
    Returns:
        dict: The input data with normalized tags field
    """
    if "tags" in data and isinstance(data["tags"], str):
        data["tags"] = [int(t) for t in data["tags"].split(",") if t.strip()]
    return data


def create_site(data, form_data=None, files=None):
    """
    Create a new site with the provided data.
    Args:
        data (dict): The input data for the new site
        form_data (ImmutableMultiDict, optional): Form data containing image metadata.
        files (ImmutableMultiDict, optional): Files containing image uploads.
    Returns:
        dict: The created site serialized as a dictionary
    """

    try:
        data = _normalize_tags(data)
        location = WKTElement(f"POINT({data['lat']} {data['lon']})", srid=4326)
        new_site = Site(
            name=data["name"],
            des_short=data["des_short"],
            des_long=data["des_long"],
            location=location,
            visible=data.get("visible", True),
            id_category=data.get("id_category"),
            condition=data.get("condition", "REGULAR"),
            opening_year=data.get("opening_year", None),
            id_city=data["id_city"],
            id_creator=data.get("id_creator"),
        )
        db.session.add(new_site)

        # Procesar tags
        if "tags" in data:
            for id_tag in data["tags"]:
                tag = Tag.query.get(id_tag)
                if tag:
                    new_site.tags.append(tag)

        db.session.flush()  # Para obtener el ID sin commit

        # Procesar imágenes si se proporcionan
        if form_data:
            image_result = _process_images_for_new_site(new_site.id, form_data, files)
            if "error" in image_result:
                print(
                    f"Error processing images for new site {new_site.id}: {image_result['error']}"
                )
                db.session.rollback()
                return image_result

        db.session.commit()
        return site_schema.dump(new_site)

    except KeyError as e:
        db.session.rollback()
        return {"error": f"Falta el campo {str(e)}"}
    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}


def edit_site_data(data, site_id, form_data=None, files=None):
    """
    Edit an existing site with the provided data.
    Args:
        data (dict): The input data for the site update
        site_id (int): The ID of the site to update
        form_data (ImmutableMultiDict, optional): Form data containing image metadata.
        files (ImmutableMultiDict, optional): Files containing image uploads.
    Returns:
        dict: The updated site serialized as a dictionary
    """
    from models.history import create_history

    try:
        data = _normalize_tags(data)
        site = Site.query.get(site_id)
        location = WKTElement(f"POINT({data['lat']} {data['lon']})", srid=4326)
        enable_edit = False
        enable_state = False
        enable_tags = False

        if not site:
            return {"error": "Sitio no encontrado"}

        point_shape = to_shape(site.location)
        lat, lon = point_shape.coords.xy
        if (
            site.name != data["name"]
            or site.des_short != data["des_short"]
            or site.des_long != data["des_long"]
            or site.visible != data["visible"]
            or site.id_category != data["id_category"]
            or site.opening_year != data["opening_year"]
            or site.id_city != data["id_city"]
            or lat[0] != float(data["lat"])
            or lon[0] != float(data["lon"])
        ):
            enable_edit = True

        if site.condition != Condition[data["condition"]]:
            enable_state = True

        if "tags" in data:
            current_tag_ids = {str(tag.id) for tag in site.tags}
            new_tag_ids = set(data["tags"])
            if current_tag_ids != new_tag_ids:
                enable_tags = True

        # Actualizar datos del sitio
        site.name = data["name"]
        site.des_short = data["des_short"]
        site.des_long = data["des_long"]
        site.location = location
        site.visible = data["visible"]
        site.id_category = data["id_category"]
        site.condition = Condition[data["condition"]]
        site.opening_year = data["opening_year"]
        site.id_city = data["id_city"]
        site.tags = []
        if "tags" in data:
            for id_tag in data["tags"]:
                tag = Tag.query.get(id_tag)
                if tag:
                    site.tags.append(tag)

        # Procesar imágenes si se proporcionan
        if form_data:
            image_result = _process_images_for_existing_site(site_id, form_data, files)
            if "error" in image_result:
                db.session.rollback()
                return image_result

        db.session.commit()

        # Crear historial si hay cambios
        if enable_edit or enable_state or enable_tags:
            id_user = session.get("user_id")

        if enable_edit:
            create_history(
                data={
                    "id_user": id_user,
                    "id_site": site_id,
                    "operation": "UPDATE_SITE",
                }
            )
        if enable_state:
            create_history(
                data={
                    "id_user": id_user,
                    "id_site": site_id,
                    "operation": "UPDATE_STATE",
                }
            )
        if enable_tags:
            create_history(
                data={
                    "id_user": id_user,
                    "id_site": site_id,
                    "operation": "UPDATE_TAGS",
                }
            )

        return site_schema.dump(site)

    except KeyError as e:
        db.session.rollback()
        return {"error": f"Falta el campo {str(e)}"}
    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}


def delete_site_by_id(site_id):
    """
    Soft delete a site by its ID.
    Args:
        site_id (int): The ID of the site to delete
    Returns:
        dict: Confirmation message of deletion
    """
    try:
        site = Site.query.get(site_id)
        if not site:
            return {"error": "Sitio no encontrado"}
        site.deleted_at = db.func.current_timestamp()
        db.session.commit()
        return {"message": "Sitio eliminado correctamente"}
    except Exception as e:
        return {"error": str(e)}


def add_category_to_site(site_id, id_category):
    """
    Add a category to a site.
    Args:
        site_id (int): The ID of the site
        id_category (int): The ID of the category to add
    Returns:
        dict: The updated site serialized as a dictionary
    """
    try:
        site = Site.query.get(site_id)
        if not site:
            return {"error": "Sitio no encontrado"}
        category_obj = Category.query.get(id_category)

        site.category = category_obj
        db.session.commit()
        return site_schema.dump(site)
    except Exception as e:
        return {"error": str(e)}


def add_tag_to_site(site_id, id_tag):
    """
    Add a tag to a site.
    Args:
        site_id (int): The ID of the site
        id_tag (int): The ID of the tag to add
    Returns:
        dict: The updated site serialized as a dictionary
    """
    try:
        site = Site.query.get(site_id)
        if not site:
            return {"error": "Sitio no encontrado"}

        tag = Tag.query.get(id_tag)
        if not tag:
            return {"error": "Etiqueta no encontrada"}
        if tag in site.tags:
            return {"error": "El sitio ya tiene esta etiqueta"}
        site.tags.append(tag)
        db.session.commit()
        return site_schema.dump(site)
    except Exception as e:
        return {"error": str(e)}


def get_sites_for_export(
    search=None,
    name=None,
    id_city=None,
    id_state=None,
    id_category=None,
    created_from=None,
    created_to=None,
    visible=None,
    tags=None,
    sort=None,
    sort_order=None,
):
    """
    Retrieve sites for export based on various filters.
    Args:
        search (str, optional): Search term for name or short description.
        name (str, optional): Filter by site name.
        id_city (int, optional): Filter by city ID.
        id_state (int, optional): Filter by state ID.
        id_category (int, optional): Filter by category ID.
        created_from (int, optional): Filter by opening year from.
        created_to (int, optional): Filter by opening year to.
        visible (bool, optional): Filter by visibility.
        tags (list, optional): List of tag IDs to filter by.
        sort (str, optional): Field to sort by.
        sort_order (str, optional): Sort order ('asc' or 'desc').
    Returns:
        list: A list of sites formatted for export
    """

    sites_data = get_filters_sites(
        search=search,
        name=name,
        id_city=id_city,
        id_state=id_state,
        id_category=id_category,
        created_from=created_from,
        created_to=created_to,
        visible=visible,
        tags=tags,
        page=None,
        sort=sort,
        sort_order=sort_order,
    )

    sites = sites_data["items"]
    export_data = []
    for site in sites:
        tags_string = ", ".join([tag["name"] for tag in site.get("tags", [])])

        export_data.append(
            {
                "id": site.get("id", ""),
                "name": site.get("name", ""),
                "des_short": site.get("des_short", ""),
                "city": site.get("city", ""),
                "state": site.get("state", ""),
                "condition": site.get("condition", ""),
                "register_date": site.get("register_date", ""),
                "lat": site.get("lat", ""),
                "lon": site.get("lon", ""),
                "tags": tags_string,
            }
        )

    return export_data


def has_rated_the_site(site, user_id):
    """
    Check if a user has already rated a site.
    Args:
        site (Site): The site object
        user_id (int): The ID of the user
    Returns:
        bool: True if the user has rated the site, False otherwise
    """
    return site.reviews.filter_by(user_id=user_id).first() is not None


def rate_site(site_id, comment, rating, user_id):
    """
    Rate a site with a comment and rating.
    Args:
        site_id (int): The ID of the site to rate
        comment (str): The comment for the review
        rating (int): The rating value
        user_id (int): The ID of the user submitting the review
    Returns:
        dict: The created review serialized as a dictionary
    """
    try:
        site = get_site_by_id(site_id)
        if not site:
            return {"error": "Sitio no encontrado"}
        if has_rated_the_site(site, user_id):
            return {"error": "El usuario ya ha calificado este sitio"}
        review = Review.create_review(
            comment=comment, rating=rating, site_id=site_id, user_id=user_id
        )
        if "error" in review:
            return review
        return review_schema.dump(review)
    except Exception as e:
        return {"error": str(e)}


def get_all_sites_for_select():
    """
    Retrieve all sites for selection purposes.
    Args:
        None
    Returns:
        list: A list of tuples containing site IDs and names
    """
    try:
        sites = Site.query.with_entities(Site.id, Site.name).order_by(Site.name).all()
        return [(site.id, site.name) for site in sites]
    except Exception as e:
        print(f"Error al obtener sitios para select: {e}")
        return []


def get_sites_filter_api(
    name=None,
    description=None,
    city=None,
    province=None,
    year_from=None,
    year_to=None,
    tags=None,
    id_user=None,
    order_by="name",
    order="asc",
    lat=None,
    lon=None,
    radius=2,
    page=1,
    per_page=25,
    is_favorite=False,
):
    """
    Retrieve sites based on various filters for API consumption.
    Args:
        name (str, optional): Filter by site name.
        description (str, optional): Filter by site short description.
        city (int, optional): Filter by city ID.
        province (int, optional): Filter by province ID.
        year_from (int, optional): Filter by opening year from.
        year_to (int, optional): Filter by opening year to.
        tags (list, optional): List of tag IDs to filter by.
        id_user (int, optional): User ID for favorite filtering.
        order_by (str, optional): Field to order by. Defaults to "name".
        order (str, optional): Order direction ("asc" or "desc"). Defaults to "asc".
        lat (float, optional): Latitude for location filtering.
        lon (float, optional): Longitude for location filtering.
        radius (int, optional): Radius in kilometers for location filtering. Defaults to 2.
        page (int, optional): Page number for pagination. Defaults to 1.
        per_page (int, optional): Items per page for pagination. Defaults to 25.
        is_favorite (bool, optional): Filter by favorite sites if True.
    Returns:
        tuple: A tuple containing the filtered sites data and HTTP status code
    """



    validation_erros = {}
    if lat is not None:
        lat = float(lat)
        if not (-90 <= lat <= 90):
            validation_erros["lat"] = "Must be a valid latitude"
    if lon is not None:
        lon = float(lon)
        if not (-180 <= lon <= 180):
            validation_erros["lon"] = "Must be a valid longitude"
    if per_page <= 0 or per_page > 100:
        validation_erros["per_page"] = "Must be between 1 and 100"

    if validation_erros:
        return {"error": validation_erros}, 400
    try:
        query = Site.query.filter(Site.visible.is_(True), Site.deleted_at.is_(None))

        if name or description:
            filters = []
            if name:
                filters.append(Site.name.ilike(f"%{name}%"))
            if description:
                filters.append(Site.des_short.ilike(f"%{description}%"))
            if filters:
                query = query.filter(or_(*filters))
        if id_user and is_favorite:
            query = query.join(
                favorite_sites, (favorite_sites.c.site_id == Site.id)
            ).filter(favorite_sites.c.user_id == id_user)
        if city:
            query = query.join(Site.city).filter(City.id == city)
        if province:
            query = query.join(Site.city).filter(City.state_id == province)
        if year_from:
            query = query.filter(Site.opening_year >= year_from)
        if year_to:
            query = query.filter(Site.opening_year <= year_to)
        if tags:
            for id_tag in tags:
                query = query.filter(Site.tags.any(Tag.id == id_tag))
        if lat is not None and lon is not None:
            user_location = WKTElement(f"POINT({lon} {lat})", srid=4326)
            try:
                user_wkt_point = f"SRID=4326;POINT({lat} {lon})"
                user_location_geog = db.func.ST_GeogFromText(user_wkt_point)
                query = query.filter(Site.location.ST_DWithin(user_location_geog, 1000))
            except Exception as e:
                print(f"Error converting to Geography: {e}")
                query = query.filter(
                    Site.location.ST_DWithin(user_location, 33)
                )  # Approx 100 meters
            print("Filtered by location within 100 meters")
            print(f"Cantidad de sitios encontrados: {query.count()}")
        if order_by == "average_rating":
            avg_rating_coalesced = db.func.coalesce(
                db.func.avg(Review.rating), 0
            ).label("avg_rating")

            query = (
                query.outerjoin(Site.reviews.and_(Review.state == ReviewState.APPROVED))
                .group_by(Site.id)
                .order_by(avg_rating_coalesced.desc())
            )
            if order and order == "desc":
                query = query.order_by(avg_rating_coalesced.desc())
            else:
                query = query.order_by(avg_rating_coalesced.asc())
        else:
            sort_col = getattr(Site, order_by, None)
            if sort_col is not None:
                if order and order == "desc":
                    query = query.order_by(sort_col.desc())
                else:
                    query = query.order_by(sort_col.asc())

        paginated_sites = query.paginate(page=page, per_page=per_page, error_out=False)
        sites = paginated_sites.items
        total_sites = paginated_sites.total
        return {
            "data": sites_schema.dump(sites),
            "meta": {
                "page": page,
                "per_page": per_page,
                "total": total_sites,
            },
        }, 200
    except Exception as e:
        return {
            "error": {"code": "server_error", "message": "An unexpected error ocurred"}
        }, 500


def create_site_api(
    name,
    short_description,
    description,
    city,
    province,
    country,
    lat,
    lon,
    tags,
    state_of_conservation,
    id_creator,
    inserted_at=None,
    updated_at=None,
):
    """
    Create a new site via API.
    Args:
        name (str): Name of the site
        short_description (str): Short description of the site
        description (str): Long description of the site
        city (str): City where the site is located
        province (str): Province where the site is located
        country (str): Country where the site is located
        lat (float): Latitude of the site
        lon (float): Longitude of the site
        tags (list): List of tag names associated with the site
        state_of_conservation (str): State of conservation of the site
        id_creator (int): ID of the user creating the site
        inserted_at (datetime, optional): Insertion timestamp
        updated_at (datetime, optional): Update timestamp
    Returns:
        tuple: A tuple containing the created site data and HTTP status code
    """


    try:
        location = WKTElement(f"POINT({lon} {lat})", srid=4326)
        id_city = City.query.filter_by(name=city).first()
        id_state = State.query.filter_by(name=province).first().id
        if not id_city:
            city = create_city(name=city, state_id=id_state)
            id_city = city
        else:
            id_city = id_city.id

        new_site = Site(
            name=name,
            des_short=short_description,
            des_long=description,
            location=location,
            id_city=id_city,
            id_creator=id_creator,
            id_category=None,
            visible=False,
            opening_year=None,
            condition=Condition[state_of_conservation],
        )

        db.session.add(new_site)
        if tags:
            for tag_name in tags:
                id_tag = Tag.query.filter_by(name=tag_name).first()
                if id_tag:
                    id_tag = id_tag.id
                    tag = Tag.query.get(id_tag)
                    if tag:
                        new_site.tags.append(tag)
        db.session.commit()
        return site_schema.dump(new_site), 201
    except KeyError as e:
        return {
            "error": {
                "code": "invalid_data",
                "message": "Invalid input data",
                "details": {"name": ["This filed is required"]},
            }
        }, 400
    except Exception as e:
        return {"error": {"code": "unauthorized"}}, 500


def get_site_api(site_id):
    """
    Retrieve a site by its ID via API.
    Args:
        site_id (int): The ID of the site to retrieve
    Returns:
        tuple: A tuple containing the site data and HTTP status code
    """
    try:
        site = Site.query.filter(
            Site.id == site_id, Site.visible.is_(True), Site.deleted_at.is_(None)
        ).first()
        if not site:
            return {"error": {"code": "not_found", "message": "Site not found"}}, 404
        return site_schema.dump(site), 200
    except Exception as e:
        return {
            "error": {"code": "server_error", "message": "An unexpected error ocurred"}
        }, 500


def set_favorite_site(site_id):
    """
    Add a site to the user's favorites via API.
    Args:
        site_id (int): The ID of the site to add to favorites
    Returns:
        tuple: A tuple containing a message and HTTP status code
    """
    try:
        site = Site.query.get(site_id)
        if not site:
            return {"error": {"code": "not_found", "message": "Site not found"}}, 404

        id_user = get_jwt_identity()

        user = get_user_by_id_query(id_user)

        if site in user.favorite_sites:
            return {"message": "Site is already in favorites"}, 200

        user.favorite_sites.append(site)
        db.session.commit()
        return {"message": "Site added to favorites"}, 200
    except Exception as e:
        return {
            "error": {"code": "server_error", "message": "An unexpected error ocurred"}
        }, 500


def clear_favorite_site_api(site_id):
    """
    Remove a site from the user's favorites via API.
    Args:
        site_id (int): The ID of the site to remove from favorites
    Returns:
        tuple: A tuple containing a message and HTTP status code
    """
    try:
        site = Site.query.get(site_id)
        if not site:
            return {"error": {"code": "not_found", "message": "Site not found"}}, 404
        id_user = get_jwt_identity()
        user = get_user_by_id_query(id_user)
        if site not in user.favorite_sites:
            return {
                "message": "Site is not in favorites",
            }, 200

        user.favorite_sites.remove(site)
        db.session.commit()
        return {"message": "Site removed from favorites"}, 200
    except Exception as e:
        return {
            "error": {"code": "server_error", "message": "An unexpected error ocurred"}
        }, 500


def get_favorite_sites_api(page, per_page, sort):
    """
    Retrieve the user's favorite sites via API.
    Args:
        page (int): Page number for pagination
        per_page (int): Items per page for pagination
        sort (str): Sort order ("asc" or "desc")
    Returns:
        tuple: A tuple containing the favorite sites data and HTTP status code
    """
    try:
        id_user = get_jwt_identity()

        sort_column = Site.created_at.desc()
        if sort == "asc":
            sort_column = Site.created_at.asc()
        elif sort == "desc":
            sort_column = Site.created_at.desc()

        favorite_sites_query = (
            db.session.query(Site)
            .join(favorite_sites, (favorite_sites.c.site_id == Site.id))
            .order_by(sort_column)
            .filter(favorite_sites.c.user_id == id_user)
            .filter(Site.visible.is_(True))
            .filter(Site.deleted_at.is_(None))
            .paginate(page=page, per_page=per_page, error_out=False)
        )
        sites = favorite_sites_query.items
        total_sites = favorite_sites_query.total
        return {
            "data": sites_schema.dump(sites),
            "meta": {
                "page": page,
                "per_page": per_page,
                "total": total_sites,
            },
        }, 200
    except Exception as e:
        return {
            "error": {"code": "server_error", "message": "An unexpected error ocurred"}
        }, 500


def _process_new_image_uploads(
    site_id, image_files, titles, descriptions, orders, cover_image_value
):
    """
    Process new image uploads for a site.
    Args:
        site_id (int): The ID of the site
        image_files (list): List of image file objects
        titles (list): List of image titles
        descriptions (list): List of image descriptions
        orders (list): List of image orders
        cover_image_value (str): The value indicating which image is the cover
    Returns:
        dict: A dictionary indicating success or containing an error message
    """
    try:
        for i, file_obj in enumerate(image_files):
            title = titles[i] if i < len(titles) else ""

            if title.strip() and file_obj and file_obj.filename:
                is_cover = cover_image_value == f"new_{i}"

                order = int(orders[i]) if i < len(orders) and orders[i] else i
                description = descriptions[i] if i < len(descriptions) else ""

                create_image(
                    site_id=site_id,
                    file=file_obj,
                    title=title.strip(),
                    description=description.strip(),
                    order=order,
                    is_cover=is_cover,
                )
        return {"success": True}
    except Exception as e:
        return {"error": f"Error al procesar la imagen '{title}': {str(e)}"}


def _process_images_for_new_site(site_id, form_data, files):
    """
    Pricess images for a new site
    Args:
        site_id (int): The ID of the site
        form_data (ImmutableMultiDict): Form data containing image metadata
        files (ImmutableMultiDict): Files containing image uploads
    Returns:
        dict: A dictionary indicating success or containing an error message
    """
    try:
        titles = form_data.getlist("image_titles[]")
        descriptions = form_data.getlist("image_descriptions[]")
        orders = form_data.getlist("image_orders[]")
        cover_image_value = form_data.get("cover_image")
        image_files = files.getlist("image_files[]")
        if not image_files:
            return {
                "error": "Debe proporcionar al menos una imagen para crear el sitio."
            }

        result = _process_new_image_uploads(
            site_id=site_id,
            image_files=image_files,
            titles=titles,
            descriptions=descriptions,
            orders=orders,
            cover_image_value=cover_image_value,
        )
        if "error" in result:
            raise Exception(result["error"])
        return {"success": True}
    except Exception as e:
        return {"error": f"Error procesando imágenes: {str(e)}"}


def _process_images_for_existing_site(site_id, form_data, files):
    """
    Process images for an existing site
    Args:
        site_id (int): The ID of the site
        form_data (ImmutableMultiDict): Form data containing image metadata
        files (ImmutableMultiDict): Files containing image uploads
    Returns:
        dict: A dictionary indicating success or containing an error message
    """

    try:
        delete_ids = form_data.getlist("delete_images[]")
        cover_image_value = form_data.get("cover_image")
        for image_id in delete_ids:
            if image_id and image_id.strip():
                img_to_delete = Image.query.get(int(image_id))
                if img_to_delete and img_to_delete.is_cover:
                    if (
                        cover_image_value
                        and cover_image_value != f"existing_{image_id}"
                    ):
                        img_to_delete.is_cover = False
                        db.session.add(img_to_delete)
                        db.session.flush()
                    else:
                        return {
                            "error": "No puedes eliminar la imagen de portada sin seleccionar una nueva."
                        }
                delete_result = delete_image(int(image_id))
                if "error" in delete_result:
                    return delete_result

        existing_ids = form_data.getlist("existing_ids[]")
        existing_titles = form_data.getlist("image_titles[]")
        existing_descriptions = form_data.getlist("image_descriptions[]")
        existing_orders = form_data.getlist("image_orders[]")
        cover_image = form_data.get("cover_image")

        for i, image_id in enumerate(existing_ids):
            if image_id and image_id.strip() and i < len(existing_titles):
                image = Image.query.get(int(image_id))
                if image and image.site_id == site_id:
                    image.alt_title = existing_titles[i]
                    image.description = (
                        existing_descriptions[i]
                        if i < len(existing_descriptions)
                        else ""
                    )
                    image.order = (
                        int(existing_orders[i])
                        if i < len(existing_orders) and existing_orders[i]
                        else i
                    )
                    if cover_image == f"existing_{image_id}":
                        image.is_cover = True
                    else:
                        image.is_cover = False

        new_titles = form_data.getlist("new_image_titles[]")
        new_descriptions = form_data.getlist("new_image_descriptions[]")
        new_orders = form_data.getlist("new_image_orders[]")
        new_files = files.getlist("new_image_files[]")

        upload_result = _process_new_image_uploads(
            site_id=site_id,
            image_files=new_files,
            titles=new_titles,
            descriptions=new_descriptions,
            orders=new_orders,
            cover_image_value=cover_image,
        )

        if "error" in upload_result:
            return upload_result

        return {"success": True}

    except Exception as e:
        return {"error": f"Error procesando imágenes: {str(e)}"}


def get_site_with_images(site_id):
    """
    Retrieve a site by its ID along with its associated images.
    Args:
        site_id (int): The ID of the site to retrieve
    Returns:
        dict: The site serialized as a dictionary with images
    """


    site = get_site_by_id(site_id)
    if site:
        images = get_images_by_site(site_id)
        site["images"] = images_schema.dump(images)

    return site
