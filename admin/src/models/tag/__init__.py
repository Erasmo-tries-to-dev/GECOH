from database import db
from models.tag.tag import Tag
from models.tag.tag import TagSchema
import re
import unicodedata
from marshmallow import ValidationError
from sqlalchemy import asc, desc
from models.site.site import Site
tag_schema = TagSchema()
tags_schema = TagSchema(many=True)


def create_slug(name):
    """
    Create a valid slug from a name.
    
    Args:
        name (str): The name from which the slug will be generated
        
    Returns:
        str: The generated slug, normalized and without special characters
    """
    slug = re.sub(r"[^\w\s-]", "", name.lower())
    slug = slug.replace("ñ", "__enie__").replace("Ñ", "__enie__")
    slug = unicodedata.normalize("NFD", slug)
    slug = slug.encode("ascii", "ignore").decode("utf-8")
    slug = slug.replace("__enie__", "ñ")
    slug = re.sub(r"[-\s]+", "-", slug)
    slug = slug.strip("-")
    return slug


def validate_slug(slug):
    """
    Validate that a slug is unique and not empty.
    
    Args:
        slug (str): The slug to validate
        
    Returns:
        bool: True if the slug is valid
        
    Raises:
        ValueError: If the slug is empty or already exists in the database
    """
    if not slug:
        raise ValueError("El nombre de la etiqueta no puede estar vacío.")
    if Tag.query.filter(Tag.slug == slug).first():
        raise ValueError("El nombre de la etiqueta no puede repetirse.")
    return True


def validate_name(name):
    """
    Validate that a tag name meets the requirements.
    
    Args:
        name (str): The name to validate
        
    Returns:
        bool: True if the name is valid
        
    Raises:
        ValueError: If the name doesn't meet length requirements or already exists
    """
    if len(name) < 3 or len(name) > 50:
        raise ValueError("El nombre de la etiqueta debe tener entre 3 y 50 caracteres.")
    if Tag.query.filter(Tag.name == name).first():
        raise ValueError("El nombre de la etiqueta no puede repetirse.")
    return True

def create_tag(data):
    """
    Create a new tag in the database.
    
    Args:
        data (dict): Dictionary with the tag data
        
    Returns:
        dict: The created tag in serialized format
        
    Raises:
        ValidationError: If the data doesn't pass schema validation
        Exception: If any other error occurs during creation
    """
    try:
        new_tag = tag_schema.load(data)

        new_tag.name = new_tag.name.strip()
        new_tag.slug = create_slug(new_tag.name)

        validate_name(new_tag.name)
        validate_slug(new_tag.slug)

        db.session.add(new_tag)
        db.session.commit()
        return tag_schema.dump(new_tag)

    except ValidationError as e:
        raise ValidationError(e.messages)
    except Exception as e:
        raise Exception(str(e))


def edit_tag(id_tag, data):
    """
    Edit an existing tag.
    
    Args:
        id_tag (int): The ID of the tag to edit
        data (dict): Dictionary with the new tag data
        
    Returns:
        dict: The edited tag in serialized format
        
    Raises:
        Exception: If the tag doesn't exist or an error occurs during editing
        KeyError: If required fields are missing in the data
    """
    try:
        tag = Tag.query.get(id_tag)
        if not tag:
            raise Exception("Etiqueta no encontrada")

        new_name = data.get("name", tag.name).strip()

        if tag.name != new_name:
            validate_name(new_name)
            new_slug = create_slug(new_name)
            validate_slug(new_slug)
            tag.name = new_name
            tag.slug = new_slug

            db.session.commit()
        return tag_schema.dump(tag)
    except KeyError as e:
        raise KeyError(f"Falta el campo {str(e)}")
    except Exception as e:
        raise Exception(str(e))


def delete_tag(id_tag):
    """
    Delete a tag from the database.
    
    Args:
        id_tag (int): The ID of the tag to delete
        
    Returns:
        dict: Confirmation message of deletion
        
    Raises:
        Exception: If the tag doesn't exist or is assigned to any site
    """
    try:
        tag = Tag.query.get(id_tag)
        if not tag:
            raise Exception("Etiqueta no encontrada")

        sites_with_tag = Site.query.filter(Site.tags.any(id=id_tag)).count()
        
        if sites_with_tag > 0:
            raise Exception(f"No se puede eliminar la etiqueta porque está asignada a {sites_with_tag} sitio(s).")
        db.session.delete(tag)
        db.session.commit()
        return {"message": "Etiqueta eliminada correctamente"}
    except Exception as e:
        raise Exception(str(e))


def get_tag_by_id(id_tag):
    """
    Get a tag by its ID.
    
    Args:
        id_tag (int): The ID of the tag to search for
        
    Returns:
        dict: The found tag in serialized format, or None if it doesn't exist
    """
    tag = Tag.query.get(id_tag)
    return tag_schema.dump(tag)


def get_all_tags(limit=None):
    """
    Get all tags from the database.
    
    Args:
        limit (int, optional): Maximum limit of tags to return
        
    Returns:
        list: List of all tags in serialized format
    """
    tags = Tag.query.all()
    if limit:
        tags = tags[:limit]
    return tags_schema.dump(tags)



def apply_sorting(query, sort_by="name", order="asc"):
    """
    Apply sorting to a tags query.
    
    Args:
        query: The SQLAlchemy query to sort
        sort_by (str): Field to sort by ('name' or 'created_at')
        order (str): Sorting direction ('asc' or 'desc')
        
    Returns:
        query: The query with sorting applied
    """
    sort_fields = {"name": Tag.name, "created_at": Tag.created_at}

    field = sort_fields.get(sort_by, Tag.name)

    if order == "desc":
        return query.order_by(desc(field))
    else:
        return query.order_by(asc(field))


def get_paginated_tags(page=1, per_page=25, sort_by="name", order="asc", search=None):
    """
    Get paginated tags with search and sorting options.
    
    Args:
        page (int): Page number (default 1)
        per_page (int): Items per page (default 25)
        sort_by (str): Field to sort by ('name' or 'created_at')
        order (str): Sorting direction ('asc' or 'desc')
        search (str, optional): Search term to filter tags
        
    Returns:
        dict: Dictionary with items (tags) and pagination information
        
    Raises:
        Exception: If an error occurs during the query
    """
    try:
        query = Tag.query
        if search:
            query = query.filter(
                (Tag.name.ilike(f"%{search}%")) | 
                (Tag.slug.ilike(f"%{search}%"))
            )
        query = apply_sorting(query, sort_by, order)

        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            "items": tags_schema.dump(pagination.items),
            "pagination": pagination,
        }
    except Exception as e:
        raise Exception(f"Error al obtener los tags: {str(e)}")