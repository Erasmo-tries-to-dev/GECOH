from database import db
from schemas import ma
from marshmallow import fields, EXCLUDE
from enum import Enum
from sqlalchemy import Enum as SQLEnum

roles_names = {
    "ADMIN": "Administrador",
    "EDITOR": "Editor",
    "USER": "Usuario",
    "MODERATOR": "Moderador",
}


class UserRol(Enum):
    ADMIN = "ADMIN"
    EDITOR = "EDITOR"
    USER = "USER"
    MODERATOR = "MODERATOR"


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(50), nullable=False)
    surname = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(128), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_sys_admin = db.Column(db.Boolean, default=False, nullable=True)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    deleted_at = db.Column(db.DateTime, nullable=True)
    role = db.Column(SQLEnum(UserRol), nullable=False, default=UserRol.USER)

    picture = db.Column(db.String(250), nullable=True)

    def __init__(
        self,
        email,
        name,
        surname,
        password,
        is_sys_admin=False,
        is_active=True,
        role=UserRol.USER,
        picture=None,
    ):
        self.email = email.lower()
        self.name = name
        self.surname = surname
        self.password = password
        self.is_sys_admin = is_sys_admin
        self.is_active = is_active
        self.role = role
        self.picture = picture


class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User
        load_instance = True
        include_fk = True
        exclude = ("password",)
        unknown = EXCLUDE

    full_name = fields.Method("get_full_name")
    created_at = fields.DateTime(format="%d/%m/%Y %H:%M")
    role_name = fields.Method("get_role_name")

    def get_full_name(self, obj):
        return f"{obj.name} {obj.surname}"

    def get_role_name(self, obj):
        role_name = {
            "ADMIN": "Administrador",
            "EDITOR": "Editor",
            "USER": "Usuario",
            "MODERATOR": "Moderador",
        }
        return role_name.get(obj.role.value, "Desconocido")
