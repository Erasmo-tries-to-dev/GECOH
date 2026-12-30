from flask_cors import CORS


def init_cors(app):
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})
