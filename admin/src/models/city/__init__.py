from models.city.city import City, CitySchema
from database import db

city_schema = CitySchema()


def create_city(name, state_id):
    """
    Create a new city in the database.
    Args:
        name (str): Name of the city
        state_id (int): ID of the associated state
    Returns:
        dict: The created city in serialized format
    """
    try:
        new_city = City(name=name, state_id=state_id)
        db.session.add(new_city)
        db.session.commit()
        return city_schema.dump(new_city)
    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}


def get_city_by_id(city_id):
    """
    Retrieve a city by its ID
    Args:
        city_id (int): The ID of the city to retrieve
    Returns:
        dict: The city serialized as a dictionary
    """
    city = City.query.get(city_id)
    if city:
        return city_schema.dump(city)
    else:
        return {"error": "Ciudad no encontrada"}


def get_all_cities():
    """
    Retrieve all cities from the database
    Args:
        None
    Returns:
        list: A list of all cities serialized as dictionaries
    """
    cities = City.query.all()
    return city_schema.dump(cities, many=True)


def set_state(id_city, id_state):
    """
    Set the state of a city.
    Args:
        id_city (int): The ID of the city to update
        id_state (int): The ID of the new state
    Returns:
        dict: The updated city in serialized format, or None if not found or error occurs
    """
    city = City.query.get(id_city)
    if city:
        city.state_id = id_state
        try:
            db.session.commit()
            return city_schema.dump(city)
        except Exception as e:
            db.session.rollback()
            return None
    else:
        return None
