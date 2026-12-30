from database import db
from models.user import get_user_by_id
from models.site import get_site_by_id
from models.history.history import History, HistorySchema, Operation
from datetime import datetime, timedelta

h_item = HistorySchema()
h_schema = HistorySchema(many=True)


def get_history():
    """
    Retrieve all history items from the database.
    Args:
        None
    Returns:
        list: A list of all history items serialized as dictionaries
    """
    hist_items = History.query.all()
    return h_schema.dump(hist_items)


def get_history_by_site(site_id):
    """
    Retrieve history items for a specific site.
    Args:
        site_id (int): The ID of the site to filter history items
    Returns:
        list: A list of history items for the specified site serialized as dictionaries
    """
    items_by_site = History.query.filter(History.id_site == site_id)
    return h_schema.dump(items_by_site)


def get_history_by_date(date):
    """
    Retrieve history items for a specific date.
    Args:
        date (str): The date to filter history items (format: 'YYYY-MM-DD')
    Returns:
        list: A list of history items for the specified date serialized as dictionaries
    """
    item_by_date = History.query.get(date)
    return h_schema.dump(item_by_date)


def get_history_by_user(user_id):
    """
    Retrieve history items for a specific user.
    Args:
        user_id (int): The ID of the user to filter history items
    Returns:
        list: A list of history items for the specified user serialized as dictionaries
    """
    item_by_user_id = History.query.get(user_id)
    return h_schema.dump(item_by_user_id)


def get_names_by_site(site_id):
    """
    Retrieve distinct user names associated with a specific site.
    Args:
        site_id (int): The ID of the site to filter user names
    Returns:
        list: A list of distinct user names for the specified site
    """
    names_by_site = (
        History.query.filter(History.id_site == site_id)
        .with_entities(History.user_name)
        .distinct()
    )
    return [name[0] for name in names_by_site]


def filter_history(hist, data):
    """
    Filter history items based on provided criteria.
    Args:
        hist (list): List of history items to filter
        data (dict): Dictionary containing filter criteria
    Returns:
        list: Filtered list of history items
    """
    timestring = "%d-%m-%Y %H:%M"
    filtered = hist
    if data["users"] is not None and data["users"] != "-1":
        filtered = [item for item in filtered if item["user_name"] == data["users"]]
    if data["action"] is not None and data["action"] != "-1":
        filtered = [item for item in filtered if item["operation"] == data["action"]]
    if data["date_from"] is not None:
        filtered = [
            item
            for item in filtered
            if datetime.strptime(item["created_at"], timestring).date()
            >= data["date_from"]
        ]
    if data["date_to"] is not None:
        filtered = [
            item
            for item in filtered
            if datetime.strptime(item["created_at"], timestring).date()
            <= data["date_to"]
        ]
    return filtered


def get_filtered_history(
    siteID, user=None, action=None, dateTo=None, dateFrom=None, page=None
):
    """
    Retrieve filtered history items based on provided criteria.
    Args:
        siteID (int): The ID of the site to filter history items
        user (str, optional): User name to filter by
        action (str, optional): Action to filter by
        dateTo (date, optional): End date to filter by
        dateFrom (date, optional): Start date to filter by
        page (int, optional): Page number for pagination
    Returns:
        dict: A dictionary containing filtered history items and total pages
    """
    hist = History.query
    if user is not None and user != "-1":
        hist = hist.filter(History.user_name == user)
    if action is not None and action != "-1":
        hist = hist.filter(History.operation == action)
    if dateFrom is not None:
        hist = hist.filter(History.created_at >= dateFrom)
    if dateTo is not None:
        date_plus = dateTo + timedelta(days=1)
        hist = hist.filter(History.created_at <= date_plus)
    hist = hist.filter(History.id_site == siteID)
    hist = hist.order_by(History.created_at.desc())
    if page is not None:
        PAGINACION = 25
        hist = hist.paginate(page=page, per_page=PAGINACION, error_out=False)
        pages = hist.pages
        hist = hist.items
    return {
        "items": h_schema.dump(hist),
        "total_pages": pages if page is not None else 1,
    }


def create_history(data):
    """
    Create a new history item in the database.
    Args:
        data (dict): Dictionary containing history item details
    Returns:
        None
    """
    id_user = data["id_user"]
    user_name = get_user_by_id(data["id_user"])["full_name"]
    id_site = data["id_site"]
    site_name = get_site_by_id(data["id_site"])["name"]
    operation = Operation[data["operation"]].value

    new_history_item = History(id_user, user_name, id_site, site_name, operation)

    db.session.add(new_history_item)
    db.session.commit()
