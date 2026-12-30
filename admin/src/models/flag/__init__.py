from models.flag.flag import Flag
from database import db
from models.flag.flag import FlagSchema
from flask import session

flag_schema = FlagSchema()
flags_schema = FlagSchema(many=True)


def get_flag_by_id(id):
    """
    Retrieve a flag by its ID.
    Args:
        id (int): The ID of the flag to retrieve
    Returns:
        dict: The flag serialized as a dictionary
    """
    return flag_schema.dump(Flag.query.get(id))


def get_flag_by_name(name):
    """
    Retrieve a flag by its name.
    Args:
        name (str): The name of the flag to retrieve
    Returns:
        dict: The flag serialized as a dictionary
    """
    return flag_schema.dump(Flag.query.filter_by(name=name).first())


def get_all_flags():
    """
    Retrieve all flags from the database.
    Args:
        None
    Returns:
        list: A list of all flags serialized as dictionaries
    """
    return flags_schema.dump(Flag.query.order_by(Flag.id).all())


def toggle_flag(id):
    """
    Toggle the state of a flag by its ID.
    Args:
        id (int): The ID of the flag to toggle
    Returns:
        dict: The updated flag serialized as a dictionary
    """
    flag = Flag.query.get(id)
    if flag:
        # if flag.id in [1, 2] and flag.message == "":
        if flag.name != "Modo reseñas activadas" and flag.message == "":
            return {"error_message": "No se puede activar una bandera sin mensaje"}
        flag.modifier_id = session.get("user_id")
        flag.toggle_state()
        db.session.commit()
    return flag_schema.dump(flag)


def create_flag(name, message="", state=False):
    """
    Create a new flag in the database.
    Args:
        name (str): The name of the flag
        message (str, optional): The message associated with the flag. Defaults to "".
        state (bool, optional): The initial state of the flag. Defaults to False.
    Returns:
        dict: The created flag serialized as a dictionary
    """
    flag = Flag(name=name, message=message, state=state)
    db.session.add(flag)
    db.session.commit()
    return flag_schema.dump(flag)


def edit_flag_message(id, new_message):
    """
    Edit the message of a flag by its ID.
    Args:
        id (int): The ID of the flag to edit
        new_message (str): The new message for the flag
    Returns:
        dict: The updated flag serialized as a dictionary
    """
    flag = Flag.query.get(id)
    if flag:
        if flag.name != "Modo reseñas activadas" and new_message == "" and flag.state:
            return {
                "error_message": "No se puede dejar una bandera activada sin mensaje"
            }
        flag.message = new_message
        flag.modifier_id = session.get("user_id")
        db.session.commit()
    return flag_schema.dump(flag)
