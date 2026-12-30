from datetime import timedelta
from os import environ
from dotenv import load_dotenv

load_dotenv()

TOKEN_EXPIRATION_MINUTES = 60


class Config:
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=TOKEN_EXPIRATION_MINUTES)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    SESSION_TYPE = "filesystem"
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_size": 10,
        "pool_recycle": 60,
    }
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)

    SECRET_KEY = environ.get("SECRET_KEY") or environ.get("JWT_SECRET_KEY")
    JWT_SECRET_KEY = environ.get("JWT_SECRET_KEY")

    OAUTH_CLIENT_ID = environ.get("OAUTH_CLIENT_ID")
    OAUTH_CLIENT_SECRET = environ.get("OAUTH_CLIENT_SECRET")
    OAUTH_DISCOVERY_URL = environ.get("OAUTH_DISCOVERY_URL")

    MINIO_SERVER = environ.get("MINIO_SERVER")
    MINIO_ACCESS_KEY = environ.get("MINIO_ACCESS_KEY")
    MINIO_SECRET_KEY = environ.get("MINIO_SECRET_KEY")
    MINIO_BUCKET = environ.get("MINIO_BUCKET", "site-images")
    MINIO_FOLDER = environ.get("MINIO_FOLDER", "site_images")


class DevelopmentConfig(Config):
    DEBUG = True
    FRONT_END_URL = environ.get("FRONT_END_URL", "http://localhost:5173")
    BACK_END_URL = environ.get("BACK_END_URL", "https://127.0.0.1:5000")
    SQLALCHEMY_DATABASE_URI = environ.get("SQLALCHEMY_DATABASE_URI")
    SESSION_COOKIE_SECURE = False

    CORS_ORIGINS = [
        "https://127.0.0.1:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "https://localhost:5173",
    ]
    MINIO_SECURE = False


class ProductionConfig(Config):
    SQLALCHEMY_DATABASE_URI = environ.get("DATABASE_URL")
    FRONT_END_URL = environ.get("FRONT_END_URL", "")
    BACK_END_URL = environ.get("BACK_END_URL", "")
    CORS_ORIGINS = [FRONT_END_URL] if FRONT_END_URL else []
    MINIO_SECURE = True
    SESSION_COOKIE_SECURE = True


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = environ.get("DATABASE_URL")


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
