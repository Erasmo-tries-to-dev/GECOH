
## Proceso de creacion de base de datos
```bash
sudo pacman -S postgis

# Iniciar el servicio de postgresql
sudo systemctl start postgresql.service
# Habilitar el servicio de postgresql para que inicie al arrancar el sistema
sudo systemctl enable postgresql.service

# Acceder a la consola de postgres
# Crear usuario y base de datos
sudo -iu postgres psql

CREATE USER postgres WITH PASSWORD 'password';
CREATE DATABASE proyect;
GRANT ALL PRIVILEGES ON DATABASE project TO postgres;
GRANT ALL ON SCHEMA public TO postgres;

# Conectarse a la base de datos
\c project
# Habilitar la extension postgis
CREATE EXTENSION postgis;

```
## Proceso de creacion de entorno virtual
```bash
# Crear entorno virtual
python -m venv venv
# Activar entorno virtual
source venv/bin/activate
# Instalar dependencias
poetry install
# Desactivar entorno virtual
deactivate
```
## Variables de entorno
Crear un archivo .env en la carpeta admin completando las variables de entorno necesarias:
```env
FLASK_APP="src/web/app.py"
SQLALCHEMY_DATABASE_URI = "postgresql://postgres:password@localhost:5432/project"
FRONT_END_URL = "http://localhost:5173"
BACK_END_URL = "https://127.0.0.1:5000"
OAUTH_DISCOVERY_URL =  ""
OAUTH_CLIENT_ID = ""
OAUTH_CLIENT_SECRET = ""
JWT_SECRET_KEY = ""
MINIO_SERVER = ""
MINIO_ACCESS_KEY = ""
MINIO_SECRET_KEY = ""
MINIO_BUCKET = ""
```

## Correr la aplicacion flask con HTTPS y debug

```bash
flask --app app run --cert adhoc --debug
```
