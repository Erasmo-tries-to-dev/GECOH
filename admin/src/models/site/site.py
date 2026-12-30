from ast import Delete
from geoalchemy2.exc import GeoAlchemyError
from sqlalchemy.sql.dml import isinsert
from database import db
from sqlalchemy.orm import relationship
from schemas import ma
from marshmallow import fields
from models import site_tag
import enum
from geoalchemy2 import Geometry, WKTElement
from sqlalchemy.orm import Mapped
from marshmallow_sqlalchemy.convert import ModelConverter
from geoalchemy2.shape import to_shape
from models.tag import TagSchema
from models import favorite_sites
from sqlalchemy import desc


class CustomModelConverter(ModelConverter):
    """Campo de Marshmallow para manejar datos de Geometry de GeoAlchemy2."""

    def _get_field_kwargs(self, data_type):
        if isinstance(data_type, Geometry):
            return fields.Method
        return super()._get_field_class_for_data_type(data_type)


class Condition(enum.Enum):
    GOOD = "Bueno"
    REGULAR = "Regular"
    BAD = "Malo"


class Site(db.Model):
    __tablename__ = "sites"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    des_short = db.Column(db.String(255), nullable=False)
    des_long = db.Column(db.Text, nullable=False)
    opening_year = db.Column(db.Integer, nullable=True)
    visible = db.Column(db.Boolean, default=True)
    condition = db.Column(db.Enum(Condition), default=Condition.REGULAR)
    id_category = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    id_city = db.Column(db.Integer, db.ForeignKey("cities.id"), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    deleted_at = db.Column(db.DateTime, nullable=True)
    id_creator = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    location = db.Column(Geometry(geometry_type="POINT", srid=4326), nullable=True)

    creator = relationship("User", backref="created_sites", lazy=True)
    tags = relationship("Tag", secondary=site_tag, backref="sites", lazy="dynamic")
    category = relationship("Category", backref="sites", lazy=True)
    city = relationship("City", backref="sites", lazy=True)

    favorites = relationship(
        "User",
        secondary=favorite_sites,
        backref="favorite_sites",
    )

    images = db.relationship("Image", backref="site", lazy="dynamic")

    def __init__(
        self,
        name,
        des_short,
        des_long,
        location,
        visible,
        opening_year,
        id_category,
        condition,
        id_city,
        id_creator,
    ):
        self.name = name
        self.des_short = des_short
        self.des_long = des_long
        self.location = location
        self.opening_year = opening_year
        self.visible = visible
        self.id_category = id_category
        self.condition = condition
        self.id_city = id_city
        self.id_creator = id_creator

    def __repr__(self):
        return (
            f"<Site {self.name}, {self.location}, {self.opening_year}, {self.visible}>"
        )


class SiteSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Site
        load_fk = True
        model_converter = CustomModelConverter

    tags = fields.Nested(
        TagSchema,
        many=True,
    )
    images = fields.Method("get_images")
    portada = fields.Method("get_portada")
    condition = fields.Method("get_condition")
    city = fields.Method("get_name_city")
    state = fields.Method("get_state_name")
    category = fields.Method("get_category_name")
    id_category = fields.Int()
    register_date = fields.Method("get_register_date")
    location = fields.Method("serialize_location", deserialize="deserialize_location")
    lat = fields.Method("get_lat")
    lon = fields.Method("get_lng")
    creator = fields.Nested(
        "UserSchema",
        only=("email",),
        dump_only=True,
    )
    id_city = fields.Int()
    rating = fields.Method("get_rating")

    def get_portada(self, obj):
        portada_image = obj.images.filter_by(is_cover=True).first()
        if portada_image:
            return {
                "alt": portada_image.alt_title,
                "url": portada_image.public_url,
            }
        return None

    def get_images(self, obj):
        images = obj.images.order_by(desc("is_cover"), "order")
        images = sorted(images, key=lambda img: (not img.is_cover, img.order))

        images = [{"alt": image.alt_title, "url": image.public_url} for image in images]
        return images

    def get_rating(self, obj):
        from models.review.review import State

        reviews = obj.reviews

        approved_reviews = [
            review for review in reviews if review.state == State.APPROVED
        ]

        total_approved_count = len(approved_reviews)

        if total_approved_count == 0:
            return 0.0

        total_sum = sum([review.rating for review in approved_reviews])

        return round(total_sum / total_approved_count, 1)

    def get_lat(self, obj):
        if obj.location:
            punto = to_shape(obj.location)
            return punto.x
        return None

    def get_lng(self, obj):
        if obj.location:
            punto = to_shape(obj.location)
            return punto.y
        return None

    def serialize_location(self, obj):
        try:
            if obj.location:
                return str(obj.location)
            return None
        except (AttributeError, GeoAlchemyError):
            return None

    def deserialize_location(self, value):
        try:
            return WKTElement(value, srid=4326)
        except (ValueError, GeoAlchemyError):
            return None

    def get_register_date(self, obj):
        return obj.created_at.strftime("%d-%m-%Y") if obj.created_at else None

    def get_category_name(self, obj):
        return obj.category.name if obj.category else None

    def get_name_city(self, obj):
        return obj.city.name if obj.city else None

    def get_state_name(self, obj):
        return obj.city.state.name if obj.city and obj.city.state else None

    def get_condition(self, obj):
        return obj.condition.value if obj.condition else None

    def get_tags(self, obj):
        return (
            [{"id": tag.id, "name": tag.name} for tag in obj.tags] if obj.tags else []
        )
