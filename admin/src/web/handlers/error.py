from flask import render_template
from dataclasses import dataclass

@dataclass
class HTTPError:
    code: int
    message: str
    description: str


def not_found(e):
    error = HTTPError(
        code=404,
        message = "Pagina no encontrada",
        description = "La pagina que estas buscando no existe",
    )
    return render_template('error.html',error=error),404

def unauthorized(e):
    error = HTTPError(
        code=401,
        message = "No autorizado",
        description = "Usted carece de credenciales validas",
    )
    return render_template('error.html',error=error),401

def server_error(e):
    error = HTTPError(
        code=500,
        message = "Error del servidor",
        description = "El servidor ha encontrado un error inesperado",
    )
    return render_template('error.html',error=error),500
