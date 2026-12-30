# GECOH — Portal de Sitios Históricos

Aplicación web full-stack para la gestión, moderación y exploración geolocalizada de sitios históricos. Combina un **panel de administración y API REST** en Flask con un **portal público interactivo** en Vue 3 y mapas con Leaflet/PostGIS.

> **Contexto:** Este proyecto fue desarrollado originalmente **en grupo** para la materia **Proyecto de Software** (Facultad de Informática, Universidad Nacional de La Plata — 2025). Posteriormente fue adaptado y refactorizado para poder ejecutarse localmente de forma autocontenida a modo de demo de portafolio.

---

## Equipo de desarrollo original

Proyecto desarrollado en equipo para la materia **Proyecto de Software (UNLP, 2025)** junto a:

- [Franco Rodríguez](https://github.com/frodriguez-dev)
- [Juan Cruz Pissaco](https://github.com/HowToBlind7)
- [Nicolás Tenaglia](https://github.com/Nicoten02)
- [Pedro Seba](https://github.com/pedrosebaunlp)

---

## Arquitectura y Stack Tecnológico

| Capa                                 | Tecnologías                                                                                                     |
| ------------------------------------ | --------------------------------------------------------------------------------------------------------------- |
| **Backend & Panel Admin (`admin/`)** | Python, Flask, SQLAlchemy, PostgreSQL + PostGIS, Marshmallow, Flask-JWT-Extended, Flask-Session, Bcrypt, Poetry |
| **Frontend Público (`portal/`)**     | Vue 3, Vite, Vue Router, Leaflet, Tailwind CSS                                                                  |
| **Almacenamiento & Auth**            | MinIO (con _fallback_ automático a disco local) · Google OAuth 2.0 (con modo Demo local)                        |

---

## Adaptaciones para Demo Local

Para que cualquier persona pueda clonar y probar la aplicación sin depender de la infraestructura original de la cursada (servidores de la facultad, instancia externa de MinIO o credenciales de Google Cloud), se realizaron los siguientes cambios manteniendo intacta la compatibilidad con producción:

- **Almacenamiento local (_fallback_ de MinIO):** Cuando `MINIO_SERVER` queda vacío, el backend conmuta automáticamente a almacenamiento en disco (`admin/static/uploads/`) y sirve las imágenes localmente. En producción, basta con cargar las variables de MinIO para reactivarlo sin tocar código.
- **Autenticación Demo (_fallback_ de Google OAuth):** Si `OAUTH_CLIENT_ID` no está definido, el flujo de inicio de sesión del portal autentica automáticamente un usuario de prueba y emite un **JWT real**, permitiendo probar reseñas, favoritos y perfil sin configurar Google Cloud.
- **Entorno de desarrollo en HTTP plano:** Se separó `SESSION_COOKIE_SECURE` por entorno (`False` en `DevelopmentConfig`, `True` en `ProductionConfig`) y se ajustaron las URLs locales para levantar el proyecto sin certificados autofirmados (`--cert adhoc`) ni bloqueos del navegador.
- **Desacoplamiento y limpieza del repositorio:** Se eliminaron URLs hardcodeadas del entorno universitario (tanto en Flask como en `useApi.js` de Vue), se incorporó `load_dotenv()` y `admin/.flaskenv` para simplificar la CLI de Flask, y se depuraron scripts y archivos en desuso.

---

## Estructura del Proyecto

```text
.
├── admin/          # Backend Flask, API REST, modelos PostGIS y panel de administración
├── portal/         # SPA pública en Vue 3 + Vite
└── docs/           # Documentación técnica del portal
```

---

## Cómo ejecutarlo en local

### Requisitos previos

- **Python 3.12+** y **Poetry**
- **Node.js 18+** y **npm**
- **PostgreSQL** con la extensión **PostGIS** habilitada

### 1. Base de datos

Creá una base de datos en PostgreSQL (por ejemplo `project`) y habilitá PostGIS:

```sql
CREATE DATABASE project;
\c project
CREATE EXTENSION postgis;
```

### 2. Backend (`admin/`)

```bash
cd admin
cp .env.example .env
```

Editá `admin/.env` con tu cadena de conexión a PostgreSQL (`SQLALCHEMY_DATABASE_URI`). Dejá vacías las variables `MINIO_SERVER` y `OAUTH_CLIENT_ID` para usar el modo demo autocontenido.

Luego instalá dependencias, poblá la base de datos con sitios e imágenes de prueba y levantá el servidor:

```bash
poetry install
poetry run flask reset-db
poetry run flask run --debug
```

El backend y el panel de administración quedarán disponibles en `http://127.0.0.1:5000`.

### 3. Frontend (`portal/`)

En otra terminal, desde la raíz del repositorio:

```bash
cd portal
npm install
npm run dev
```

El portal público quedará disponible en `http://localhost:5173`.

---

## Datos de prueba (Seeding)

El comando `poetry run flask reset-db` crea sitios históricos de ejemplo con imágenes locales y usuarios con distintos roles (`sysadmin`, `admin`, `editor` y `user`) definidos en `admin/src/web/scripts/seeds2.py`.

- **Panel de Administración:** iniciá sesión en `http://127.0.0.1:5000` con cualquiera de las credenciales de prueba del _seed_.
- **Portal Público:** hacé clic en el botón de inicio de sesión para autenticarte automáticamente con el usuario demo (JWT real).
