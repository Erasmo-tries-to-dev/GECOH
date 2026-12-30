from database import db

site_tag = db.Table(
    "site_tags",
    db.Column("site_id", db.Integer, db.ForeignKey("sites.id"), primary_key=True),
    db.Column("tag_id", db.Integer, db.ForeignKey("tags.id"), primary_key=True),
)
favorite_sites = db.Table(
    "favorite_sites",
    db.Column("user_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column("site_id", db.Integer, db.ForeignKey("sites.id"), primary_key=True),
)

from models.user.user import User
from .image.image import Image
from .category.category import Category
from .state import State
from .city import City
from .tag.tag import Tag
from .review.review import Review
from .site.site import Site
from .history.history import History