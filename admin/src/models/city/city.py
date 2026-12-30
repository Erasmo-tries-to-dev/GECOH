from database import db
from sqlalchemy.orm import relationship
from schemas import ma
from marshmallow import fields


class City(db.Model):
    __tablename__ = "cities"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    state_id = db.Column(db.Integer, db.ForeignKey("states.id"), nullable=False)
    state = relationship("State", backref="cities", lazy=True)

    def __init__(self, name, state_id):
        self.name = name
        self.state_id = state_id


class CitySchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = City
        load_instance = True
        include_fk = True
