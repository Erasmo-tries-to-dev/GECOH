from flask_wtf.form import FlaskForm
from wtforms import (
    StringField,
    SelectField,
    DateField,
    IntegerField,
    SubmitField,
)
from wtforms.validators import Optional
from models.history.history import Operation
from models.history import get_names_by_site


class HistoryFilter(FlaskForm):
    class Meta:
        csrf = False

    page = IntegerField("Página", default=1, validators=[Optional()])
    per_page = IntegerField("Elementos por página", default=10, validators=[Optional()])
    sort = StringField("Campo de ordenamiento", validators=[Optional()])
    users = SelectField(
        "Usuario",
        coerce=str,
        validators=[Optional()],
        choices=[],
    )
    action = SelectField(
        "Acción",
        validators=[Optional()],
        coerce=str,
        choices=[
            ("-1", "Todas"),
            (Operation.CREATE.value, "Creación"),
            (Operation.UPDATE_SITE.value, "Actualización sitio"),
            (Operation.UPDATE_TAGS.value, "Actualizar tags"),
            (Operation.UPDATE_STATE.value, "Actualizar estado"),
            (Operation.DELETE.value, "Eliminar"),
        ],
    )
    date_from = DateField("Fecha desde", format="%Y-%m-%d", validators=[Optional()])
    date_to = DateField("Fecha hasta", format="%Y-%m-%d", validators=[Optional()])

    submit = SubmitField("Filtrar")
    clear = SubmitField("Limpiar")

    def __init__(self, *args, site_id=None, **kwargs):
        super(HistoryFilter, self).__init__(*args, **kwargs)
        if site_id is not None:
            user_names = get_names_by_site(site_id)
            self.users.choices = [("-1", "Todos")] + [
                (name, name) for name in user_names
            ]
