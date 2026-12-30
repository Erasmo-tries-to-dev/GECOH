from .category import Category, CategorySchema
from database import db
from sqlalchemy.exc import IntegrityError

cat_schema = CategorySchema()
categories_schema = CategorySchema(many=True)


def get_categories():
    """
    Retrieve all categories from the database
    Args:
        None
    Returns:
        list: A list of all categories serialized as dictionaries
    """
    categories = Category.query.all()
    return categories_schema.dump(categories)


def get_category_by_id(category_id):
    """
    Retrieve a category by its ID
    Args:
        category_id (int): The ID of the category to retrieve
    Returns:
        dict: The category serialized as a dictionary
    """
    category = Category.query.get(category_id)
    return cat_schema.dump(category)


def create_category(data):
    """
    Create a new category in the database.
    Args:
        data (dict): Dictionary with the category data
    Returns:
        dict: The created category in serialized format
    """
    try:
        new_category = Category(
            name=data["name"],
        )
        db.session.add(new_category)
        db.session.commit()
        return cat_schema.dump(new_category)
    except KeyError as e:
        db.session.rollback
        return {"error": f"Falta el campo {str(e)}"}
    except IntegrityError as e:
        db.session.rollback
        return {"error": "La categoría ya existe"}
    except Exception as e:
        db.session.rollback
        return {"error": str(e)}


def edit_category(id, name):
    """
    Edit an existing category.
    Args:
        id (int): The ID of the category to edit
        name (str): The new name for the category
    Returns:
        dict: The edited category in serialized format
    Raises:
        Exception: If the category doesn't exist or an error occurs during editing
        KeyError: If required fields are missing in the data
    """
    try:
        category = Category.query.get(id)
        if not category:
            return {"error": "Categoría no encontrada"}, 404

        category.name = name

        db.session.commit()
        return cat_schema.dump(category)
    except KeyError as e:
        return {"error": f"Falta el campo {str(e)}"}
    except Exception as e:
        return {"error": str(e)}
