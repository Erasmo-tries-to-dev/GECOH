from database import db
from sqlalchemy.orm import relationship
from schemas import ma
from marshmallow import fields
from enum import StrEnum


class Operation(StrEnum):
    CREATE = "Alta de sitio"
    UPDATE_STATE = "Actualización del estado del sitio"
    UPDATE_TAGS = "Actualizacion de etiquetas del sitio"
    UPDATE_SITE = "Edicion de informacion del sitio"
    DELETE = "Baja de sitio"


class History(db.Model):
    __tablename__ = "history"

    id = db.Column(db.Integer, primary_key=True)

    id_user = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    user_name = db.Column(db.String(100), nullable=False)

    id_site = db.Column(db.Integer, db.ForeignKey("sites.id"), nullable=False)
    site_name = db.Column(db.String(100), nullable=False)

    operation = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    user = relationship("User", backref="users", lazy=True)
    site = relationship("Site", backref="sites", lazy=True)

    def __init__(self, id_user, user_name, id_site, site_name, operation):
        self.id_user = id_user
        self.user_name = user_name
        self.id_site = id_site
        self.site_name = site_name
        self.operation = operation


class HistorySchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = History
        load_instance = True
        include_fk = True

    created_at = fields.DateTime(format="%Y-%m-%d %H:%M")
