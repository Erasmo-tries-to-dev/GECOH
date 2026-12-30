from oauthlib.oauth2 import WebApplicationClient


def init_Oauth(app):
    """Initialize OAuth client for the application if credentials are configured."""
    client_id = app.config.get("OAUTH_CLIENT_ID")
    app.oauth_client = WebApplicationClient(client_id) if client_id else None
