import logging

from flask import current_app
from flask_sqlalchemy import SQLAlchemy

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%M:%S",
)
logger = logging.getLogger(__name__)

db = SQLAlchemy()


def init_db(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()

    @app.teardown_request
    def close_session(exception=None):
        db.session.remove()


def reset_db():
    with current_app.app_context():
        db.drop_all()
        logging.info("🗑  DB droppeada")
        db.create_all()
        logging.info("🔄 DB recreada")
