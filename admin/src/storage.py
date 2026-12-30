from flask import current_app
from minio import Minio


class Storage:
    _client = None

    @classmethod
    def get_client(cls):
        """Obtiene el cliente de MinIO (singleton)"""
        if cls._client is None:
            cls._init_client()
        return cls._client

    @classmethod
    def _init_client(cls):
        """Inicializa el cliente de MinIO sin verificar bucket"""
        try:
            cls._client = Minio(
                current_app.config["MINIO_SERVER"],
                access_key=current_app.config["MINIO_ACCESS_KEY"],
                secret_key=current_app.config["MINIO_SECRET_KEY"],
                secure=True,  # Usar HTTPS
            )

            # current_app.logger.info(
            #   "✅ Cliente MinIO inicializado (sin verificar bucket)"
            # )

        except Exception as e:
            current_app.logger.error(f"❌ Error inicializando MinIO: {e}")
            # No lanzar excepción
            cls._client = None


def init_storage(app):
    """Inicializa el storage con la app de Flask"""
    # Esto asegura que el cliente se inicialice cuando se crea la app
    with app.app_context():
        Storage._init_client()
    return Storage
