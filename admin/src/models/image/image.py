from database import db
from datetime import datetime
import enum
from schemas import ma
from marshmallow import fields, validate


class ImageType(enum.Enum):
    PORTADA = "portada"
    GALERIA = "galeria"


class Image(db.Model):
    __tablename__ = "images"

    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey("sites.id"), nullable=False)

    public_url = db.Column(db.String(500), nullable=False)
    alt_title = db.Column(db.String(255), nullable=False)

    description = db.Column(db.Text)
    order = db.Column(db.Integer, default=0)
    is_cover = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def __init__(
        self, site_id, public_url, alt_title, description=None, order=0, is_cover=False
    ):
        self.site_id = site_id
        self.public_url = public_url
        self.alt_title = alt_title
        self.description = description
        self.order = order
        self.is_cover = is_cover

    def __repr__(self):
        return f"<Image {self.id} - {self.alt_title}>"


class ImageSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Image
        include_fk = True


image_schema = ImageSchema()
images_schema = ImageSchema(many=True)
