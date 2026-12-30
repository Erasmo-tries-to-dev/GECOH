from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    SubmitField,
    TextAreaField,
    BooleanField,
    SelectField,
    IntegerField,
    SelectMultipleField,
    ValidationError,
)
from models.site.site import Condition
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from models.category import get_categories
from models.city import get_all_cities
from models.state import get_all_states
from models.tag import get_all_tags


class SiteForm(FlaskForm):
    name = StringField(
        "Nombre",
        validators=[
            DataRequired(message="El nombre es obligatorio."),
            Length(
                min=3, max=75, message="El nombre debe tener entre 3 y 75 caracteres."
            ),
        ],
    )
    des_short = StringField(
        "Descripción corta",
        validators=[
            DataRequired(message="La descripción corta es obligatoria."),
            Length(
                max=255, message="La descripción corta no debe exceder 255 caracteres."
            ),
        ],
    )
    des_long = TextAreaField(
        "Descripción larga",
        validators=[
            Optional(),
            Length(
                max=2000,
                message="La descripción larga no debe exceder 2000 caracteres.",
            ),
        ],
    )
    lat = StringField(
        "Latitud",
        validators=[DataRequired(message="La latitud es obligatoria.")],
    )
    lon = StringField(
        "Longitud",
        validators=[DataRequired(message="La longitud es obligatoria.")],
    )
    opening_year = IntegerField(
        "Año de apertura",
        default=2025,
        validators=[
            Optional(),
            NumberRange(
                min=1500, max=2025, message="Ingrese un año válido entre 1500 y 2025."
            ),
        ],
    )
    visible = BooleanField("Visible", default=False)
    condition = SelectField(
        "Condición",
        choices=[(cond.name, cond.value) for cond in Condition],
        validators=[DataRequired()],
    )
    id_category = SelectField(
        "Categoría",
        coerce=int,
        validators=[Optional()],
    )
    id_city = SelectField(
        "Ciudad", coerce=str, validators=[DataRequired()], validate_choice=False
    )
    id_state = SelectField("Provincia", coerce=int, validators=[DataRequired()])
    tags = SelectMultipleField(
        "Etiquetas",
        coerce=int,
        validators=[Optional()],
        description="Selecciona una o más etiquetas para este sitio.",
    )

    submit = SubmitField("Guardar")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.id_category.choices = [(c["id"], c["name"]) for c in get_categories()]
        self.id_city.choices = [(c["id"], c["name"]) for c in get_all_cities()]
        self.tags.choices = [(c["id"], c["name"]) for c in get_all_tags()]
        self.id_state.choices = [(c["id"], c["name"]) for c in get_all_states()]


class SiteFilterForm(FlaskForm):
    class Meta:
        csrf = False

    name = StringField("Nombre", validators=[Optional(), Length(max=75)])
    search = StringField(
        "Buscar en descripción", validators=[Optional(), Length(max=255)]
    )
    page = IntegerField("Página", default=1, validators=[Optional()])

    id_category = SelectField("Categoría", coerce=int, validators=[Optional()])
    id_city = SelectField(
        "Ciudad",
        coerce=int,
        validators=[Optional()],
    )
    id_state = SelectField(
        "Provincia",
        coerce=int,
        validators=[Optional()],
    )
    condition = SelectField(
        "Condición",
        choices=[("", "Todas")] + [(cond.name, cond.value) for cond in Condition],
        validators=[Optional()],
    )
    visible = SelectField(
        "Visible",
        choices=[("", "Todos"), ("true", "Habilitado"), ("false", "Deshabilitado")],
        validators=[Optional()],
    )
    created_from = IntegerField(
        "Creado desde",
        validators=[
            Optional(),
            NumberRange(min=1500, max=2026, message="Ingrese un año válido."),
        ],
    )
    created_to = IntegerField(
        "Creado hasta",
        validators=[
            Optional(),
            NumberRange(min=1500, max=2026, message="Ingrese un año válido."),
        ],
    )
    tags = SelectMultipleField(
        "Etiquetas",
        coerce=int,
        validators=[Optional()],
        description="Filtrar por una o más etiquetas.",
    )
    submit = SubmitField("Buscar")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.id_category.choices = [(-1, "Todas")] + [
            (c["id"], c["name"]) for c in get_categories()
        ]
        self.id_city.choices = [(-1, "Todas")] + [
            (c["id"], c["name"]) for c in get_all_cities()
        ]
        self.id_state.choices = [(-1, "Todas")] + [
            (c["id"], c["name"]) for c in get_all_states()
        ]
        self.tags.choices = [(c["id"], c["name"]) for c in get_all_tags()]

    def validate_created_to(self, field):
        year_from = self.created_from.data
        year_to = field.data
        if year_from is not None and year_to is not None:
            if year_to < year_from:
                raise ValidationError(
                    f"El año 'Hasta' ({year_to}) no puede ser anterior al año 'Desde' ({year_from})."
                )
