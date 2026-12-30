from sqlalchemy.exc import IntegrityError
from database import db
from models.user.user import User, UserRol
from models.user.user import UserSchema
from encryption import criptio
from flask import session
from sqlalchemy.orm import scoped_session, sessionmaker

user_schema = UserSchema()
users_schema = UserSchema(many=True)

PERMISSIONS = {
    UserRol.ADMIN.value: [
        "view_users",
        "create_user",
        "edit_user",
        "delete_user",
        "restore_user",
        "view_sites",
        "create_site",
        "edit_site",
        "delete_site",
        "create_tag",
        "edit_tag",
        "delete_tag",
        "view_tags",
        "export_csv",
        "view_history",
        "view_reviews",
        "approve_review",
        "reject_review",
        "delete_review",
    ],
    UserRol.EDITOR.value: [
        "view_sites",
        "create_site",
        "edit_site",
        "view_tags",
        "create_tag",
        "edit_tag",
        "delete_tag",
        "view_history",
        "view_reviews",
        "approve_review",
        "reject_review",
        "delete_review",
    ],
    UserRol.USER.value: [],
    UserRol.MODERATOR.value: [
        "view_reviews",
        "approve_review",
        "reject_review",
        "delete_review",
    ],
}


def get_permissions(rol):
    """
    Retrieve permissions for a given user role.
    Args:
        rol (str): The role of the user
    Returns:
        list: A list of permissions associated with the role
    """
    return PERMISSIONS.get(rol, [])


def _validate_user_data(data, require_password=True):
    """
    Validate user data for required fields.
    Args:
        data (dict): Dictionary containing user data
        require_password (bool): Whether to require the password field
    Returns:
        str or None: Error message if validation fails, None otherwise
    """
    if not data.get("email"):
        return "El email es obligatorio"
    if require_password and not data.get("password"):
        return "La contraseña es obligatoria"
    if not data.get("name") or not data.get("surname"):
        return "Nombre y apellido son obligatorios"
    return None


def _is_sys_admin():
    """
    Check if the current user is a system administrator.
    Args:
        None
    Returns:
        bool: True if the user is a system administrator, False otherwise
    """
    user_id = session.get("user_id")
    if user_id:
        user = get_user_by_id(user_id)
        if user["is_sys_admin"]:
            return True
        else:
            return False
    return False


def _normalize_user_data(data):
    """
    Normalize user data by stripping whitespace and setting default values.
    Args:
        data (dict): Dictionary containing user data
    Returns:
        dict: Normalized user data
    """
    return {
        "email": data["email"].strip().lower(),
        "name": data["name"].strip(),
        "surname": data["surname"].strip(),
        "password": data.get("password"),
        "is_active": data.get("is_active", True),
        "role": data.get("role", UserRol.USER.value),
        "is_sys_admin": data.get("is_sys_admin", None),
    }


def _hash_password(password):
    """
    Hash a password using criptio.
    Args:
        password (str): The password to hash
    Returns:
        str: The hashed password
    """
    return criptio.generate_password_hash(password).decode("utf-8")


def _base_query():
    """
    Create a base query for users, filtering out system administrators if the current user is not one.
    Args:
        None
    Returns:
        sqlalchemy.orm.query.Query: The base query for users
    """
    query = User.query
    if not _is_sys_admin():
        query = query.filter(User.is_sys_admin.is_(False) | User.is_sys_admin.is_(None))
    return query.filter(User.deleted_at.is_(None))


def check_user(email, password):
    """
    Check user credentials.
    Args:
        email (str): The user's email
        password (str): The user's password
    Returns:
        User or None: The user object if credentials are valid, None otherwise
    """
    user = User.query.filter_by(email=email, deleted_at=None).first()
    if user and criptio.check_password_hash(user.password, password):
        return user
    return None


def get_all_users(limit=None):
    """
    Retrieve all users from the database, with an optional limit.
    Args:
        limit (int, optional): The maximum number of users to retrieve
    Returns:
        list: A list of users serialized as dictionaries
    """
    query = _base_query()
    if limit:
        query = query.limit(limit)
    users = query.all()
    return users_schema.dump(users)


def get_user_by_id(user_id):
    """
    Retrieve a user by their ID.
    Args:
        user_id (int): The ID of the user to retrieve
    Returns:
        dict or None: The user serialized as a dictionary, or None if not found
    """
    session = scoped_session(sessionmaker(bind=db.engine))
    try:
        user = session.query(User).get(user_id)
        return user_schema.dump(user) if user else None
    finally:
        session.remove()


def check_user_exists(email):
    """
    Check if a user exists by email.
    Args:
        email (str): The email of the user to check
    Returns:
        User or None: The user object if found, None otherwise
    """
    user = User.query.filter_by(email=email).first()
    return user


def create_public_user(email, unique_id, name, picture):
    """
    Create a public user if they do not already exist.
    Args:
        email (str): The user's email
        unique_id (str): A unique identifier for the user
        name (str): The user's name
        picture (str): The user's profile picture URL
    Returns:
        dict: The created or existing user serialized as a dictionary
    """
    try:
        user = check_user_exists(email)
        if user:
            return user_schema.dump(user)
        surname = name.split(" ")[-1] if " " in name else ""
        new_name = name.split(" ")[0] if " " in name else name
        new_user = User(
            email=email,
            password=unique_id,
            name=new_name,
            surname=surname,
            picture=picture,
        )
        db.session.add(new_user)
        db.session.commit()
        return user_schema.dump(new_user)
    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}


def get_user_by_email(email):
    """
    Retrieve a user by their email.
    Args:
        email (str): The email of the user to retrieve
    Returns:
        dict or None: The user serialized as a dictionary, or None if not found
    """
    user = _base_query().filter_by(email=email).first()
    return user_schema.dump(user)


def get_filtered_users(
    email=None, is_active=None, role=None, page=1, sort=None, order="asc"
):
    """
    Retrieve filtered users based on provided criteria.
    Args:
        email (str, optional): Email substring to filter by
        is_active (bool, optional): Active status to filter by
        role (str, optional): Role to filter by
        page (int, optional): Page number for pagination
        sort (str, optional): Column to sort by
        order (str, optional): Sort order ("asc" or "desc")
    Returns:
        dict: A dictionary containing filtered users and pagination info
    """
    query = _base_query()

    if email:
        query = query.filter(User.email.ilike(f"%{email}%"))
    if is_active is not None:
        query = query.filter(User.is_active == is_active)

    if role:
        query = query.filter(User.role == role)

    if sort:
        sort_col = getattr(User, sort, None)
        if sort_col is not None:
            if order == "desc":
                query = query.order_by(sort_col.desc())
            else:
                query = query.order_by(sort_col.asc())

    per_page = 25
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return {
        "items": users_schema.dump(pagination.items),
        "page": pagination.page,
        "pages": pagination.pages,
        "total": pagination.total,
    }


def create_super_admin(data):
    """
    Create a super administrator user.
    Args:
        data (dict): Dictionary containing user data
    Returns:
        dict: The created user in serialized format or an error message
    """
    try:
        error = _validate_user_data(data)
        if error:
            return {"error": error}

        user_data = _normalize_user_data(data)

        new_user = User(
            email=user_data["email"],
            name=user_data["name"],
            surname=user_data["surname"],
            password=_hash_password(user_data["password"]),
            is_active=user_data["is_active"],
            is_sys_admin=True,
            role=UserRol.ADMIN,
        )
        db.session.add(new_user)
        db.session.commit()
        return user_schema.dump(new_user)
    except (IntegrityError, KeyError, Exception) as e:
        db.session.rollback()
        if isinstance(e, IntegrityError):
            return {"error": "El email ya está registrado"}
        elif isinstance(e, KeyError):
            return {"error": f"Falta el campo {str(e)}"}
        else:
            return {"error": str(e)}


def restore_user(user_id):
    """
    Restore a deleted user by their ID.
    Args:
        user_id (int): The ID of the user to restore
    Returns:
        dict: A message indicating success or an error message
    """
    try:
        user = User.query.get(user_id)
        if not user:
            return {"error": "Usuario no encontrado"}

        if user.deleted_at:
            user.deleted_at = None

        user.is_active = True

        db.session.commit()
        return {"message": "Usuario restaurado correctamente"}

    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}


def create_user(data):
    """
    Create a new user.
    Args:
        data (dict): Dictionary containing user data
    Returns:
        dict: The created user in serialized format or an error message
    """
    try:
        error = _validate_user_data(data)
        if error:
            return {"error": error}

        if data.get("is_sys_admin") and not _is_sys_admin():
            data["is_sys_admin"] = None

        user_data = _normalize_user_data(data)

        existing_user = User.query.filter_by(
            email=user_data["email"]
        ).first()  # buscar solo eliminados
        if existing_user:
            if existing_user.deleted_at:
                # Usuario con ese email existe pero está desactivado
                return {"restore_candidate": user_schema.dump(existing_user)}
            else:
                # Usuario activo con ese email → error normal
                return {"error": "El email ya está registrado"}

        new_user = User(
            email=user_data["email"],
            name=user_data["name"],
            surname=user_data["surname"],
            password=_hash_password(user_data["password"]),
            is_active=user_data["is_active"],
            is_sys_admin=user_data["is_sys_admin"],
            role=UserRol[user_data["role"]],
        )
        db.session.add(new_user)
        db.session.commit()
        return user_schema.dump(new_user)

    except (IntegrityError, KeyError, Exception) as e:
        db.session.rollback()
        if isinstance(e, IntegrityError):
            return {"error": "El email ya está registrado"}
        elif isinstance(e, KeyError):
            return {"error": f"Falta el campo {str(e)}"}
        else:
            return {"error": str(e)}


def edit_user(data):
    """
    Edit an existing user.
    Args:
        data (dict): Dictionary containing user data
    Returns:
        dict: The edited user in serialized format or an error message
    """
    try:
        user = _base_query().filter_by(id=data.get("id")).first()
        if not user:
            return {"error": "Usuario no encontrado"}

        error = _validate_user_data(data, require_password=False)
        if error:
            return {"error": error}

        user_data = _normalize_user_data(data)
        user.email = user_data["email"]
        user.name = user_data["name"]
        user.surname = user_data["surname"]

        if user_data["password"]:
            user.password = _hash_password(user_data["password"])

        if user_data["is_active"] is not None:
            user.is_active = user_data["is_active"]

        if user_data["role"]:
            user.role = user_data["role"]

        if user_data["is_sys_admin"] is not None and _is_sys_admin():
            user.is_sys_admin = user_data["is_sys_admin"]
        db.session.commit()
        return user_schema.dump(user)

    except (IntegrityError, KeyError, Exception) as e:
        db.session.rollback()
        if isinstance(e, IntegrityError):
            return {"error": "El email ya está registrado"}
        elif isinstance(e, KeyError):
            return {"error": f"Falta el campo {str(e)}"}
        else:
            return {"error": str(e)}


def delete_user_by_id(user_id):
    """
    Delete a user by their ID (soft delete).
    Args:
        user_id (int): The ID of the user to delete
    Returns:
        dict: A message indicating success or an error message
    """
    try:
        user = User.query.get(user_id)
        if not user:
            return {"error": "Usuario no encontrado"}

        if user.deleted_at:
            return {"error": "El usuario ya está eliminado"}

        user.deleted_at = db.func.now()
        user.is_active = False
        db.session.commit()
        return {"message": "Usuario eliminado correctamente"}

    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}


def set_favorite_site(site_id):
    """
    Add a site to the user's favorite sites.
    Args:
        site_id (int): The ID of the site to add to favorites
    Returns:
        dict: A message indicating success or an error message
    """
    try:
        user_id = session.get("user_id")
        if not user_id:
            return {
                "error": {"code": "unauthorized", "message": "Authentication required"}
            }, 401

        site = Site.query.get(site_id)
        if not site:
            return {"error": {"code": "not_found", "message": "Site not found"}}, 404
        user = User.query.get(user_id)
        if site in user.favorite_sites:
            return {"message": "Sitio ya esta en favoritos"}, 204
        user.favorite_sites.append(site)
        db.session.commit()
        return {"message": "Sitio agregado a favoritos"}, 204

    except Exception as e:
        db.session.rollback()
        return {
            "error": {"code": "server_error", "message": "An unexpected error ocurred"}
        }, 500


def clear_favorite_site_api(site_id):
    """
    Remove a site from the user's favorite sites.
    Args:
        site_id (int): The ID of the site to remove from favorites
    Returns:
        dict: A message indicating success or an error message
    """
    try:
        user_id = session.get("user_id")
        if not user_id:
            return {
                "error": {"code": "unauthorized", "message": "Authentication required"}
            }, 401

        site = Site.query.get(site_id)
        if not site:
            return {"error": {"code": "not_found", "message": "Site not found"}}, 404
        user = User.query.get(user_id)
        if site not in user.favorite_sites:
            return {"message": "Sitio no esta en favoritos"}, 204
        user.favorite_sites.remove(site)
        db.session.commit()
        return {"message": "Sitio removido de favoritos"}, 204

    except Exception as e:
        db.session.rollback()
        return {
            "error": {"code": "server_error", "message": "An unexpected error ocurred"}
        }, 500


def get_favorite_sites_api():
    """
    Retrieve the user's favorite sites.
    Args:
        None
    Returns:
        dict: A list of favorite sites or an error message
    """
    try:
        user_id = session.get("user_id")
        if not user_id:
            return {
                "error": {"code": "unauthorized", "message": "Authentication required"}
            }, 401

        user = User.query.get(user_id)
        favorite_sites = user.favorite_sites.all()

        from models.site.site import SiteSchema

        sites_schema = SiteSchema(many=True)
        return sites_schema.dump(favorite_sites), 200

    except Exception as e:
        return {
            "error": {"code": "server_error", "message": "An unexpected error ocurred"}
        }, 500


def get_user_by_id_query(user_id):
    """
    Retrieve a user by their ID without serialization.
    Args:
        user_id (int): The ID of the user to retrieve
    Returns:
        User or None: The user object if found, None otherwise
    """
    return db.session.query(User).filter(User.id == user_id).first()


def is_site_favorite(site_id, user_id):
    """
    Check if a site is in the user's favorite sites.
    Args:
        site_id (int): The ID of the site to check
        user_id (int): The ID of the user
    Returns:
        bool: True if the site is a favorite, False otherwise
    """
    from models.site.site import Site

    try:
        # Recupero el objeto Site
        site = Site.query.get(site_id)
        # Recupero el objeto User (sin serializar)
        user = get_user_by_id_query(user_id)
        if not user or not site:
            return False
        return site in user.favorite_sites
    except Exception as e:
        return False
