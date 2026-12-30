from flask_bcrypt import Bcrypt

criptio = Bcrypt()


def init_bcrypt(app):
    criptio.init_app(app)
