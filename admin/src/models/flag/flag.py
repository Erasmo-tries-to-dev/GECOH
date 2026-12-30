from database import db
from schemas import ma
from sqlalchemy.orm import relationship
from marshmallow import fields


class Flag(db.Model):
    __tablename__ = "flags"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    message = db.Column(db.String(255), nullable=True)
    state = db.Column(db.Boolean, default=False)
    modifier_at = db.Column(
        db.DateTime, server_default=db.func.now(), onupdate=db.func.now(), nullable=True
    )
    modifier_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    modifier = db.relationship("User", backref="modified_flags", lazy=True)

    def __init__(self, name, message=None, state=False):
        self.name = name
        self.message = message
        self.state = state

    def __repr__(self):
        return f"<Flag: {self.name} Mensaje: {self.message} Estado {self.state}>"

    def toggle_state(self):
        self.state = not self.state
        db.session.commit()


class FlagSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Flag
        load_instance = True

    modifier = fields.Nested("UserSchema", only=("full_name",))
    modifier_at = fields.DateTime(format="%d-%m-%Y %H:%M")
