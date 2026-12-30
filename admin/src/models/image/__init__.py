import os
import random
import shutil
import uuid

from flask import current_app
from werkzeug.datastructures import FileStorage

from storage import Storage
from database import db
from .image import Image

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_FILE_SIZE_MB = 5
MAX_IMAGES_PER_SITE = 10


def _use_local_storage():
    """Devuelve True si no hay servidor MinIO configurado (modo portafolio/local)."""
    return not bool(current_app.config.get("MINIO_SERVER"))


def _allowed_file(filename):
    """
    Check if the file has an allowed extension.
    Args:
        filename (str): The name of the file
    Returns:
        bool: True if the file is allowed, False otherwise
    """
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _validate_file(file):
    """
    Validate the uploaded file.
    Args:
        file (FileStorage): The uploaded file
    Raises:
        ValueError: If the file is invalid
    """
    if not file or not file.filename:
        raise ValueError("Debe seleccionar un archivo")

    if not _allowed_file(file.filename):
        raise ValueError("Formato no permitido. Solo JPG, PNG o WEBP")

    # ✅ Verificar que el archivo sea legible
    try:
        current_pos = file.tell()
        file.seek(0)
        file.read(1)
        file.seek(current_pos)
    except Exception as e:
        raise ValueError(f"El archivo no se puede leer: {str(e)}")

    # Verificar tamaño
    current_pos = file.tell()
    file.seek(0, os.SEEK_END)
    size_bytes = file.tell()
    file.seek(current_pos)

    if size_bytes == 0:
        raise ValueError("El archivo está vacío (0 bytes).")

    size_mb = size_bytes / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise ValueError(
            f"El archivo supera el tamaño máximo permitido de {MAX_FILE_SIZE_MB}MB."
        )


def _upload_to_local(file, site_id):
    """
    Guarda la imagen en admin/static/uploads/<site_id>/ y devuelve su URL local.
    """
    ext = file.filename.rsplit(".", 1)[1].lower() if "." in file.filename else "jpg"
    filename = f"{uuid.uuid4()}.{ext}"
    upload_dir = os.path.join(current_app.static_folder, "uploads", str(site_id))
    os.makedirs(upload_dir, exist_ok=True)

    file.seek(0)
    file.save(os.path.join(upload_dir, filename))

    base_url = (
        current_app.config.get("BACK_END_URL") or "https://127.0.0.1:5000"
    ).rstrip("/")
    return f"{base_url}/static/uploads/{site_id}/{filename}"


def _upload_to_minio(file, site_id):
    """
    Upload a file to MinIO and return its public URL.
    Args:
        file (FileStorage): The file to upload
        site_id (int): The ID of the site associated with the file
    Returns:
        str: The public URL of the uploaded file
    """
    try:
        client = Storage.get_client()
        bucket = current_app.config["MINIO_BUCKET"]

        # Generar nombre único
        ext = file.filename.rsplit(".", 1)[1].lower() if "." in file.filename else "jpg"
        object_name = (
            f"{current_app.config['MINIO_FOLDER']}/{site_id}/{uuid.uuid4()}.{ext}"
        )

        file.seek(0)
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)

        client.put_object(
            bucket_name=bucket,
            object_name=object_name,
            data=file,
            length=file_size,
            content_type=file.mimetype,
        )

        endpoint_url = current_app.config.get("MINIO_ENDPOINT_URL")
        if not endpoint_url:
            minio_server = current_app.config["MINIO_SERVER"]
            endpoint_url = f"https://{minio_server}"

        public_url = f"{endpoint_url}/{bucket}/{object_name}"
        return public_url

    except Exception as e:
        current_app.logger.error(f"❌ Error subiendo a MinIO: {e}")
        raise


def create_image(site_id, file, title, description=None, order=0, is_cover=False):
    """
    Create a new image for a site.
    """
    try:
        _validate_file(file)

        # Subir a disco local o a MinIO según configuración
        public_url = (
            _upload_to_local(file, site_id)
            if _use_local_storage()
            else _upload_to_minio(file, site_id)
        )

        # Crear en BD
        image = Image(
            site_id=site_id,
            public_url=public_url,
            alt_title=title,
            description=description,
            order=order,
            is_cover=is_cover,
        )

        db.session.add(image)
        db.session.commit()
        return image

    except Exception as e:
        current_app.logger.error(f"Error creando imagen: {e}")
        raise


def get_images_by_site(site_id):
    """
    Retrieve all images for a given site, ordered by their order field.
    """
    return Image.query.filter_by(site_id=site_id).order_by(Image.order.asc()).all()


def delete_image(image_id):
    """
    Delete an image by its ID.
    """
    image = Image.query.get(image_id)
    if not image:
        return {"error": "Imagen no encontrada"}

    if image.is_cover:
        return {"error": "No se puede eliminar la imagen de portada"}

    try:
        if _use_local_storage() or "/static/uploads/" in image.public_url:
            rel_path = image.public_url.split("/static/", 1)[-1]
            local_path = os.path.join(current_app.static_folder, rel_path)
            if os.path.exists(local_path):
                os.remove(local_path)
        else:
            storage = Storage()
            bucket = current_app.config["MINIO_BUCKET"]
            object_name = image.public_url.split(f"{bucket}/")[-1]
            storage._client.remove_object(bucket_name=bucket, object_name=object_name)
    except Exception as e:
        current_app.logger.error(f"Error eliminando imagen del storage: {e}")

    db.session.delete(image)
    db.session.commit()
    return {"success": True}


def seed_site_images(sites_list, image_directory):
    """
    Seed images for a list of sites from a specified directory.
    """
    try:
        if not os.path.exists(image_directory):
            print(f"⚠️ La carpeta {image_directory} no existe. Saltando carga.")
            return 0

        available_images = [
            f
            for f in os.listdir(image_directory)
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
        ]

        if not available_images:
            print(f"⚠️ No se encontraron imágenes en {image_directory}")
            return 0

        count_success = 0

        for site_data in sites_list:
            site_id = site_data["id"]
            site_name = site_data["name"]

            num_images = random.randint(1, 3)
            selected_images = random.sample(
                available_images, k=min(num_images, len(available_images))
            )

            for i, filename in enumerate(selected_images):
                file_path = os.path.join(image_directory, filename)

                try:
                    with open(file_path, "rb") as f:
                        file_obj = FileStorage(
                            stream=f, filename=filename, content_type="image/jpeg"
                        )

                        is_cover = i == 0

                        create_image(
                            site_id=site_id,
                            file=file_obj,
                            title=f"Imagen de {site_name}",
                            description="Generada por seed",
                            order=i,
                            is_cover=is_cover,
                        )
                        count_success += 1
                except Exception as e:
                    print(f"  ❌ Error en sitio {site_id} con imagen {filename}: {e}")

        return count_success
    except Exception as e:
        print(f"❌ Error general en seed_site_images: {str(e)}")
        return 0


def clear_minio_data(folder_name):
    """
    Clear all objects in a specified folder in MinIO (or local uploads in dev).
    """
    if _use_local_storage():
        uploads_dir = os.path.join(current_app.static_folder, "uploads")
        if not os.path.exists(uploads_dir):
            return "uploads/", 0
        count = sum(len(files) for _, _, files in os.walk(uploads_dir))
        shutil.rmtree(uploads_dir)
        return "uploads/", count

    prefix = f"{folder_name}/" if not folder_name.endswith("/") else folder_name

    try:
        client = Storage.get_client()
        bucket = current_app.config["MINIO_BUCKET"]

        if not client.bucket_exists(bucket):
            print(f"⚠️ El bucket '{bucket}' no existe.")
            return prefix, 0

        objects = client.list_objects(bucket, prefix=prefix, recursive=True)

        count = 0
        for obj in objects:
            client.remove_object(bucket, obj.object_name)
            count += 1

        return prefix, count
    except Exception as e:
        print(f"❌ Error al limpiar MinIO: {str(e)}")
        return prefix, 0
