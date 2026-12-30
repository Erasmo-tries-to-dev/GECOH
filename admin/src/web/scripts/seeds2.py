import logging
import os
import random
from typing import Dict, List

from flask import current_app

from database import db
from models import category, city, site, state, tag
from models.flag import create_flag
from models.history import create_history
from models.image import clear_minio_data, seed_site_images
from models.review.review import Review, State
from models.user import UserRol, create_super_admin, create_user
from web.scripts.mocks.sites import SITES as MOCKED_SITES
from web.scripts.mocks.users import ADMIN_EMAIL as MOCKED_ADMIN_EMAIL
from web.scripts.mocks.users import EXTRA_USERS as MOCKED_EXTRA_USERS

# Configuración de Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%M:%S",
)
logger = logging.getLogger(__name__)


# --- CAPA DE DATOS (Configuration) ---
class SeedData:
    """
    Contiene los datos estáticos para el seeding.
    En producción, esto podría cargarse desde un JSON o YAML.
    """

    ADMIN_EMAIL = MOCKED_ADMIN_EMAIL  # Referencia para creadores

    USERS = [
        {
            "email": "sys_admin@mail.com",
            "name": "Pepe",
            "surname": "Garcia",
            "password": "sysadmin",
            "role": UserRol.ADMIN.value,
            "is_sys_admin": True,
        },
        {
            "email": "admin@mail.com",
            "name": "Pepe",
            "surname": "Gonzalez",
            "password": "admin",
            "role": UserRol.ADMIN.value,
        },
        {
            "email": "user@mail.com",
            "name": "Juan",
            "surname": "Perez",
            "password": "user",
            "role": UserRol.USER.value,
        },
        {
            "email": "editor@mail.com",
            "name": "Maria",
            "surname": "Lopez",
            "password": "editor",
            "role": UserRol.EDITOR.value,
        },
        # ... (Aquí irían el resto de tus 40 usuarios resumidos en diccionarios)
        # Para el ejemplo completo, asumiremos que están aquí.
    ]

    # Generador de usuarios extra para llegar a 47 sin ocupar 200 líneas
    EXTRA_USERS = MOCKED_EXTRA_USERS

    STATES = [
        "Buenos Aires",
        "Córdoba",
        "Santa Fe",
        "Mendoza",
        "Tucumán",
        "Salta",
        "Jujuy",
        "Chaco",
        "Corrientes",
        "Entre Ríos",
        "Misiones",
    ]

    CITIES = [
        {"name": "La Plata", "state_idx": 0},  # Buenos Aires
        {"name": "Mar del Plata", "state_idx": 0},  # Buenos Aires
        {"name": "Bahía Blanca", "state_idx": 0},  # Buenos Aires
        {"name": "Córdoba", "state_idx": 1},  # Córdoba
        {"name": "Rosario", "state_idx": 2},  # Santa Fe
        {"name": "Mendoza", "state_idx": 3},  # Mendoza
        {"name": "San Miguel de Tucumán", "state_idx": 4},  # Tucumán
        {"name": "Salta", "state_idx": 5},  # Salta
        {"name": "San Salvador de Jujuy", "state_idx": 6},  # Jujuy
        {"name": "Resistencia", "state_idx": 7},  # Chaco
        {"name": "Corrientes", "state_idx": 8},  # Corrientes
        {"name": "Paraná", "state_idx": 9},  # Entre Ríos
    ]

    CATEGORIES = [
        "Parque",
        "Museo",
        "Montaña",
        "Monumento / Hito",
        "Edificio Histórico",
        "Teatro / Cultural",
        "Reserva Natural",
        "Lugar de Culto",
        "Infraestructura",
    ]

    TAGS = [
        "Historia",
        "Cultura",
        "Aventura",
        "Naturaleza",
        "Gastronomía",
        "Arquitectura",
        "Patrimonio",
    ]

    # Sitios: Usamos 'creator_email' para resolver la ID dinámicamente

    SITES = MOCKED_SITES


# --- CAPA LÓGICA (Seeder Service) ---
class DatabaseSeeder:
    def __init__(self):
        self.users_map: Dict[str, int] = {}  # Map email -> id
        self.cities_map: Dict[str, int] = {}  # Map name -> id
        self.tags_map: Dict[str, int] = {}  # Map name -> id
        self.categories_map: Dict[str, int] = {}  # Map name -> id
        self.sites_list: List[Dict] = []  # To store created sites for reviews

    def run(self):
        logger.info("🚀 --- Iniciando Seeding de la Base de Datos 🌱 ---")
        try:
            # El orden es crítico por las llaves foráneas
            self._seed_users()
            self._seed_locations()
            self._seed_metadata()  # Tags y Categorias
            self._seed_sites()
            self._seed_images()
            self._seed_reviews()
            self._seed_flags()

            db.session.commit()
            logger.info("✨ --- Seeding Completado Exitosamente ✅ ---")
        except Exception as e:
            db.session.rollback()
            logger.error(
                f"Error crítico durante el seeding. Rollback ejecutado. Error: {str(e)}"
            )
            raise e

    def _seed_users(self):
        logger.info("👥 Creando usuarios...")
        all_users = SeedData.USERS + SeedData.EXTRA_USERS

        for user_data in all_users:
            # Separamos is_sys_admin porque create_user podría no esperarlo si no es super admin
            is_admin = user_data.pop("is_sys_admin", False)

            if is_admin:
                user = create_super_admin(data=user_data)
            else:
                user = create_user(data=user_data)

            # Guardamos referencia para usarla luego
            if user and "id" in user:
                self.users_map[user_data["email"]] = user["id"]

    def _seed_locations(self):
        logger.info("🗺️  Creando provincias y ciudades...")
        created_states = []

        # Provincias
        for s_name in SeedData.STATES:
            st = state.create_state(name=s_name)
            created_states.append(st)  # Asumimos que retorna objeto con ID o dict

        # Ciudades
        for c_data in SeedData.CITIES:
            # state_idx mapea al ID correcto de la provincia creada arriba
            state_id = created_states[c_data["state_idx"]]["id"]
            ct = city.create_city(name=c_data["name"], state_id=state_id)
            self.cities_map[c_data["name"]] = ct["id"]

    def _seed_metadata(self):
        logger.info("🏷️  Creando tags y categorías...")
        for t_name in SeedData.TAGS:
            t = tag.create_tag(data={"name": t_name})
            self.tags_map[t_name] = t["id"]

        for c_name in SeedData.CATEGORIES:
            c = category.create_category(data={"name": c_name})
            self.categories_map[c_name] = c["id"]

    def _seed_sites(self):
        logger.info("🏛️  Creando sitios...")

        for s_data in SeedData.SITES:
            site_data_copy = s_data.copy()

            city_name = site_data_copy.pop("city_name", None)
            creator_email = site_data_copy.pop("creator_email", None)

            city_id = self.cities_map.get(city_name)
            creator_id = self.users_map.get(creator_email)

            if not city_id or not creator_id:
                logger.warning(
                    f"⚠️ Skipping {site_data_copy.get('name')}: Faltan dependencias."
                )
                continue

            # Extraer datos relacionales
            tags_to_add = site_data_copy.pop("tags", [])
            cat_name = site_data_copy.pop("category", None)

            category_id = None
            if cat_name:
                category_id = self.categories_map.get(cat_name)
                if not category_id:
                    logger.warning(
                        f"⚠️ Categoría '{cat_name}' no encontrada para el sitio '{site_data_copy.get('name')}'."
                    )

            # Preparar payload
            site_payload = {
                **site_data_copy,  # El resto de los datos (lat, lon, desc, etc)
                "id_city": city_id,
                "id_creator": creator_id,
                "id_category": category_id,  # <--- Pasamos el ID resuelto directamente
            }

            # Crear Sitio (Ahora nace con categoría)
            new_site = site.create_site(data=site_payload)

            if not new_site:
                logger.error(f"❌ Error creando sitio {site_data_copy.get('name')}")
                continue

            self.sites_list.append(new_site)

            # Asociar Tags (Esto sí suele ser Many-to-Many y va después)
            for t_name in tags_to_add:
                if t_name in self.tags_map:
                    site.add_tag_to_site(
                        site_id=new_site["id"], id_tag=self.tags_map[t_name]
                    )

            # Crear Historial
            create_history(
                data={
                    "id_user": creator_id,
                    "id_site": new_site["id"],
                    "operation": "CREATE",
                }
            )

    def _seed_images(self):
        logger.info("📸 Gestionando imágenes en MinIO...")
        # Wrapper para la lógica de imágenes existente
        if self.sites_list:
            prefix, count = clear_minio_data(
                current_app.config.get("MINIO_FOLDER", "site_images")
            )

            logger.info(
                f"🧹 Carpeta '{prefix}' limpia: Se eliminaron {count} archivos."
            )
            SEED_IMAGES_DIR = os.path.join(os.getcwd(), "static", "seed_images")
            if os.path.exists(SEED_IMAGES_DIR):
                count_success = seed_site_images(self.sites_list, SEED_IMAGES_DIR)
                logger.info(f"✅ {count_success} imágenes subidas correctamente.")
            else:
                logger.warning(
                    f"Directorio de imágenes no encontrado: {SEED_IMAGES_DIR}"
                )

    def _seed_reviews(self):
        logger.info("💬 Generando reseñas con coherencia semántica...")
        user_ids = list(self.users_map.values())
        # Aseguramos que haya sitios creados
        if not self.sites_list:
            logger.warning("No hay sitios para crear reseñas.")
            return

        site_ids = [s["id"] for s in self.sites_list]

        if not user_ids or not site_ids:
            return

        # Definimos grupos de reseñas para asegurar coherencia entre texto y puntaje
        review_groups = [
            {
                "type": "positive",
                "rating_range": (4, 5),
                "comments": [
                    "¡Excelente lugar! Muy recomendado para ir en familia.",
                    "Una joya arquitectónica, volvería sin dudarlo.",
                    "La experiencia fue inolvidable, el paisaje es hermoso.",
                    "Muy bien cuidado y limpio. Vale la pena la visita.",
                    "El guía fue muy amable y aprendimos mucho de historia.",
                    "Simplemente espectacular. Las vistas son increíbles.",
                    "Un sitio imperdible si estás en la ciudad.",
                    "Me encantó la tranquilidad del lugar.",
                    "Instalaciones de primer nivel y muy buena atención.",
                    "Es mágico, superó mis expectativas.",
                    "Hermoso lugar para conectar con la naturaleza.",
                    "La preservación histórica es admirable.",
                    "Buen precio para la calidad de la experiencia.",
                    "Fui con amigos y la pasamos genial.",
                    "El mejor lugar que visité en este viaje.",
                ],
            },
            {
                "type": "neutral",
                "rating_range": (3, 3),
                "comments": [
                    "El lugar es lindo, pero le falta un poco de mantenimiento.",
                    "Es interesante, aunque esperaba un poco más.",
                    "Está bien para pasar el rato, pero no es la gran cosa.",
                    "Mucha gente, lo que dificultó disfrutar la experiencia.",
                    "La atención fue regular, podrían mejorar.",
                    "El precio me pareció un poco elevado para lo que ofrecen.",
                    "Bonito, pero los baños estaban cerrados.",
                    "El recorrido es corto, te quedas con ganas de más.",
                    "Interesante historia, pero la guía fue muy rápida.",
                    "El acceso es un poco complicado si no vas en auto.",
                    "Normal. Ni fu ni fa.",
                    "Lindo paisaje, pero los servicios son escasos.",
                ],
            },
            {
                "type": "negative",
                "rating_range": (1, 2),
                "comments": [
                    "Una decepción total. No volvería.",
                    "El lugar estaba sucio y descuidado.",
                    "Pésima atención por parte del personal.",
                    "No pierdan su tiempo, no vale la pena.",
                    "Muy caro y la experiencia fue mala.",
                    "Cerrado sin aviso previo, viajamos para nada.",
                    "Muy inseguro la zona, no me sentí cómodo.",
                    "Nada que ver con las fotos, muy mal mantenido.",
                    "Organización caótica, filas interminables.",
                    "El ruido era insoportable, no se podía estar.",
                    "Una lástima ver un lugar histórico en estas condiciones.",
                    "No lo recomiendo para nada.",
                ],
            },
        ]

        created_pairs = set()
        target_reviews = 200
        attempts = 0
        max_possible_combinations = len(user_ids) * len(site_ids)

        # Ajustamos el target si hay pocas combinaciones posibles para evitar bucle infinito
        target_reviews = min(target_reviews, max_possible_combinations)

        count_added = 0

        # Bucle principal
        while count_added < target_reviews and attempts < (target_reviews * 5):
            attempts += 1

            uid = random.choice(user_ids)
            sid = random.choice(site_ids)

            if (uid, sid) in created_pairs:
                continue

            # 1. Elegir aleatoriamente un tipo de sentimiento (Positivo, Neutral, Negativo)
            # Damos más peso a las positivas para que el sitio se vea "bien" en promedio
            # Weights: [Positivo (50%), Neutral (30%), Negativo (20%)]
            selected_group = random.choices(review_groups, weights=[50, 30, 20], k=1)[0]

            # 2. Elegir comentario y rating basado en ese grupo
            comment_text = random.choice(selected_group["comments"])
            rating_val = random.randint(
                selected_group["rating_range"][0], selected_group["rating_range"][1]
            )

            # 3. Determinar estado (Para reviews negativas, aumentamos chance de RECHAZADO para simular moderación)
            if selected_group["type"] == "negative":
                state_enum = random.choices(
                    [State.PENDING, State.APPROVED, State.REJECTED],
                    weights=[10, 40, 50],
                    k=1,
                )[0]
            else:
                state_enum = random.choices(
                    [State.PENDING, State.APPROVED], weights=[10, 90], k=1
                )[0]

            rejection_msg = (
                "El comentario infringe las normas de la comunidad."
                if state_enum == State.REJECTED
                else None
            )

            review = Review(
                comment=comment_text,
                rating=rating_val,
                user_id=uid,
                site_id=sid,
                state=state_enum,
                rejection_message=rejection_msg,
            )

            db.session.add(review)
            created_pairs.add((uid, sid))
            count_added += 1

        logger.info(f"Se crearon {count_added} reseñas.")

    def _seed_flags(self):
        logger.info("🚩 Configurando Flags del sistema...")
        flags = [
            {
                "name": "Modo mantenimiento de administrador",
                "message": "Sitio en mantenimiento",
                "state": False,
            },
            {
                "name": "Modo mantenimiento portal público",
                "message": "Portal público en mantenimiento",
                "state": False,
            },
            {"name": "Modo reseñas activadas", "state": True},
        ]
        for f in flags:
            create_flag(**f)


def run_seed():
    """Ejecuta el poblado de la base de datos."""
    seeder = DatabaseSeeder()
    seeder.run()
