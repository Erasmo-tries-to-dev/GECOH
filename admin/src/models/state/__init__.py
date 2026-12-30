from database import db
from models.state.state import State, StateSchema


state_schema = StateSchema()


def create_state(name):
    """
    Create a new state in the database.
    Args:
        name (str): The name of the state
    Returns:
        dict: The created state in serialized format
    """
    try:
        new_state = State(name=name)
        db.session.add(new_state)
        db.session.commit()
        return state_schema.dump(new_state)
    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}


def get_state_by_id(state_id):
    """
    Retrieve a state by its ID.
    Args:
        state_id (int): The ID of the state
    Returns:
        dict: The state in serialized format or an error message if not found
    """
    state = State.query.get(state_id)
    if state:
        return state_schema.dump(state)
    else:
        return {"error": "Estado no encontrado"}


def get_all_states():
    """
    Retrieve all states from the database.
    Args:
        None
    Returns:
        list: A list of all states serialized as dictionaries
    """
    states = State.query.all()
    return state_schema.dump(states, many=True)
