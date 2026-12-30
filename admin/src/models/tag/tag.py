from database import db
from marshmallow import fields, validate, EXCLUDE
from schemas import ma


class Tag(db.Model):
    __tablename__ = "tags"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    slug = db.Column(db.String(50), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    def __init__(self, name, slug=None):
        self.name = name
        self.slug = slug


    def __repr__(self):
        return f"<Tag: {self.name}>"


class TagSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Tag
        load_instance = True
        unknown = EXCLUDE

    name = fields.String(
        required=True,
        validate=validate.Length(
            min=3, max=50, error="El nombre del tag debe tener entre 3 y 50 caracteres."
        ),
    )
    slug = fields.String(dump_only=True)
    created_at = fields.DateTime(format="%d/%m/%Y %H:%M")