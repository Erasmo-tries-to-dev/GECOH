from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    SelectField,
    DateField,
    SubmitField,
)
from wtforms.validators import Optional
from models.review.review import State
from models.site import get_all_sites_for_select


def coerce_int_or_none(x):
    """
    Safely converts a value to an integer, returning None if empty or invalid.
    """
    if x == "" or x is None:
        return None
    try:
        return int(x)
    except (ValueError, TypeError):
        return None


def coerce_state_or_none(x):
    if x == "" or x is None:
        return None
    try:
        return State(x)
    except ValueError:
        return None


class ReviewFilterForm(FlaskForm):
    """
    Form for filtering the list of reviews.
    CSRF is disabled for use with GET method and request.args.
    """

    class Meta:
        csrf = False

    state = SelectField(
        "Estado",
        coerce=coerce_state_or_none,
        choices=[
            ("", "Todos los Estados"),
            (State.PENDING.value, "Pendiente"),
            (State.APPROVED.value, "Aprobada"),
            (State.REJECTED.value, "Rechazada"),
        ],
        validators=[Optional()],
        default=State.PENDING,
    )

    site_id = SelectField(
        "Sitio",
        coerce=coerce_int_or_none,
        validators=[Optional()],
        choices=[],
        default="",
    )

    rating = SelectField(
        "Calificación",
        coerce=coerce_int_or_none,
        choices=[
            ("", "Todas las Calificaciones"),
            (1, "★"),
            (2, "★★"),
            (3, "★★★"),
            (4, "★★★★"),
            (5, "★★★★★"),
        ],
        validators=[Optional()],
        default="",
    )

    date_from = DateField("Fecha Desde", format="%Y-%m-%d", validators=[Optional()])
    date_to = DateField("Fecha Hasta", format="%Y-%m-%d", validators=[Optional()])
    user_email = StringField("Email Usuario", validators=[Optional()])

    submit = SubmitField("Buscar")
    clear = SubmitField("Limpiar")

    def __init__(self, *args, **kwargs):
        """
        Populates the site selector choices upon form initialization.
        """
        super(ReviewFilterForm, self).__init__(*args, **kwargs)
        self.site_id.choices = [("", "Todos los Sitios")] + get_all_sites_for_select()
