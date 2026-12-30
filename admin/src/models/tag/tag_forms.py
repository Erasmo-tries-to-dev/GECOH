from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length


class TagForm(FlaskForm):
    name = StringField(
        "Nombre",
        validators=[
            DataRequired(message="El nombre es obligatorio."),
            Length(
                min=3, max=50, message="El nombre debe tener entre 3 y 50 caracteres."
            ),
        ],
    )
    submit = SubmitField("Guardar")

    def get_clean_data(self):
        return {k: v for k, v in self.data.items() if k not in ("submit", "csrf_token")}
