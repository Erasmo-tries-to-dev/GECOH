from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    BooleanField,
    SelectField,
    SubmitField,
)
from wtforms.validators import DataRequired, Length, Optional, EqualTo, Regexp, Email

from models.user.user import roles_names


class UserCreateForm(FlaskForm):

    email = StringField(
        "Correo electrónico",
        validators=[
            DataRequired(message="El correo es obligatorio."),
            Length(max=150),
            Email(message="Ingrese un correo válido."),
        ],
        render_kw={
            "required": True,
            "type": "email",
        },
    )

    password = PasswordField(
        "Contraseña",
        validators=[
            DataRequired(message="La contraseña es obligatoria."),
            Length(
                min=6,
                max=128,
                message="La contraseña debe tener entre 6 y 128 caracteres.",
            ),
        ],
    )

    confirm_password = PasswordField(
        "Confirmar contraseña",
        validators=[
            DataRequired(message="Debe confirmar la contraseña."),
            EqualTo("password", message="Las contraseñas deben coincidir."),
        ],
    )

    name = StringField(
        "Nombre",
        validators=[
        DataRequired(message="El nombre es obligatorio."), 
        Length(max=50),
        Regexp(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ]+(?:[ '-][A-Za-zÁÉÍÓÚáéíóúÑñ]+)*$", message="El nombre solo puede contener letras, espacios, guiones o apóstrofes.")
        ]
    )
    role = SelectField(
        "Rol",
        choices=[(key, roles_names[key]) for key in roles_names.keys()],
        validators=[DataRequired(message="El rol es obligatorio.")],
    )
    surname = StringField(
        "Apellido",
        validators=[
            DataRequired(message="El apellido es obligatorio."),
            Length(max=50),
            Regexp(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ]+(?:[ '-][A-Za-zÁÉÍÓÚáéíóúÑñ]+)*$", message="El apellido solo puede contener letras, espacios, guiones o apóstrofes."),
        ],
    )

    is_active = BooleanField("Activo")

    is_sys_admin = BooleanField("Permisos de SysAdmin")

    submit = SubmitField("Guardar")


class UserEditForm(FlaskForm):

    email = StringField(
        "Correo electrónico",
        validators=[
            Optional(),
            Length(max=150),
            Email(message="Ingrese un correo válido."),
        ],
        render_kw={
            "required": True,
            "type": "email",
        },
    )

    password = PasswordField(
        "Contraseña",
        validators=[
            Optional(),
            Length(
                min=6,
                max=128,
                message="La contraseña debe tener entre 6 y 128 caracteres.",
            ),
        ],
    )

    confirm_password = PasswordField(
        "Confirmar contraseña",
        validators=[
            Optional(),
            EqualTo("password", message="Las contraseñas deben coincidir."),
        ],
    )

    name = StringField(
        "Nombre",
        validators=[
        Optional(), 
        Length(max=50),
        Regexp(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ]+(?:[ '-][A-Za-zÁÉÍÓÚáéíóúÑñ]+)*$", message="El Nombre solo puede contener letras, espacios, guiones o apóstrofes."),
        ]
    )

    surname = StringField(
        "Apellido",
        validators=[
        Optional(), 
        Length(max=50),
        Regexp(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ]+(?:[ '-][A-Za-zÁÉÍÓÚáéíóúÑñ]+)*$", message="El Apellido solo puede contener letras, espacios, guiones o apóstrofes."),
        ],
    )
    role = SelectField(
        "Rol",
        choices=[(key, roles_names[key]) for key in roles_names.keys()],
        validators=[DataRequired(message="El rol es obligatorio.")],
    )
    is_active = BooleanField("Activo")

    is_sys_admin = BooleanField("Permisos de SysAdmin")

    submit = SubmitField("Guardar")


class UserFilterForm(FlaskForm):
    email = StringField(
        "Correo electrónico",
        validators=[
            Optional(),
            Length(max=150),
            Regexp(r"[^@]+@[^@]+\.[^@]+", message="Ingrese un correo válido."),
        ],
    )
    is_active = SelectField(
        "Activo",
        choices=[("", "Todos"), ("true", "Activo"), ("false", "Inactivo")],
        validators=[Optional()],
    )

    role = SelectField(
        "Rol",
        choices=[("", "Todos")]
        + [(key, roles_names[key]) for key in roles_names.keys()],
        validators=[Optional()],
    )
    submit = SubmitField("Filtrar")
