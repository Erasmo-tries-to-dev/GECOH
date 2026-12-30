from database import db
from schemas import ma
from sqlalchemy.orm import relationship
from marshmallow import fields, post_dump
import enum


class State(enum.Enum):
    PENDING = "Pendiente"
    APPROVED = "Aprobada"
    REJECTED = "Rechazada"


class Review(db.Model):
    __tablename__ = "reviews"
    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey("sites.id"), nullable=False)
    site = db.relationship("Site", backref="reviews", lazy=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    user = db.relationship("User", backref="reviews", lazy=True)
    comment = db.Column(db.String(1000), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    state = db.Column(db.Enum(State), default=State.PENDING)
    rejection_message = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    updated_at = db.Column(
        db.DateTime,
        server_default=db.func.now(),
        onupdate=db.func.now(),
        nullable=True,
    )

    def __init__(
        self,
        comment,
        rating,
        user_id,
        site_id,
        state=State.PENDING,
        rejection_message=None,
    ):
        self.comment = comment
        self.rating = rating
        self.user_id = user_id
        self.site_id = site_id
        self.state = state
        self.rejection_message = rejection_message

    def __repr__(self):
        return f"<Reseña: {self.comment} Puntuacion: {self.rating} >"


class ReviewSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Review
        include_fk = True
        load_instance = True
        exclude = ("user_id",)

    site = fields.Nested("SiteSchema", only=("name", "id"))
    user = fields.Nested("UserSchema", only=("name", "surname", "email"))
    created_at = fields.DateTime(format="%d-%m-%Y %H:%M")
    updated_at = fields.DateTime(format="%d-%m-%Y %H:%M")
    rejection_message = fields.String(allow_none=True)
    state_es = fields.Function(lambda obj: obj.state.value)

    @post_dump
    def remove_none_rejection_message(self, data, **kwargs):
        if data.get("rejection_message") is None:
            del data["rejection_message"]

        return data


review_schema = ReviewSchema()
reviews_schema = ReviewSchema(many=True)
