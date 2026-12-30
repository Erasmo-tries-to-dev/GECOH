from flask import Flask, render_template
from werkzeug.middleware.proxy_fix import ProxyFix

from cors import init_cors
from database import init_db, reset_db
from encryption import init_bcrypt
from jwt_ex import init_jwt
from Oauth import init_Oauth
from schemas import init_ma
from session import init_session
from storage import init_storage
from web.config import config
from web.controllers.api import api_bp
from web.controllers.auth import login_bp
from web.controllers.flags import bp as flags_bp
from web.controllers.reviews import bp as reviews_bp
from web.controllers.sites import bp as sites_bp
from web.controllers.tags import bp as tags_bp
from web.controllers.user_management import user_management_bp
from web.handlers.auth.auth import (
    admin_flag_protected,
    check_permissions,
    is_authenticated,
    login_required,
)
from web.handlers.error import not_found, server_error, unauthorized
from web.scripts.seeds2 import run_seed


def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)

    app.config.from_object(config[env])
    app.register_blueprint(sites_bp, url_prefix="/sites")
    app.register_blueprint(tags_bp, url_prefix="/tags")
    app.register_blueprint(flags_bp, url_prefix="/flags")
    app.register_blueprint(login_bp)
    app.register_blueprint(user_management_bp)
    app.register_blueprint(reviews_bp, url_prefix="/reseñas")
    app.register_blueprint(api_bp)
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

    @app.route("/")
    @login_required
    @admin_flag_protected
    def home():
        return render_template("home.html")

    app.register_error_handler(404, not_found)
    app.register_error_handler(401, unauthorized)
    app.register_error_handler(500, server_error)
    app.jinja_env.globals["is_authenticated"] = is_authenticated
    app.jinja_env.globals["check"] = check_permissions

    with app.app_context():
        init_db(app)
        init_session(app)
        init_bcrypt(app)
        init_ma(app)
        init_jwt(app)
        init_cors(app)
        init_storage(app)
    init_Oauth(app)

    @app.cli.command(name="reset-db")
    def resetdb():
        reset_db()
        run_seed()

    return app
