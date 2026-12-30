import { createRouter, createWebHistory } from "vue-router";

// Importación estática para la página de inicio (Mejora el LCP - Largest Contentful Paint)
import Home from "../views/Home.vue";

const routes = [
  // --- Rutas Públicas ---
  {
    path: "/",
    name: "Home",
    component: Home,
    meta: {
      title: "Inicio",
    },
  },
  {
    path: "/filter",
    name: "FilteredSites",
    component: () => import("../views/FilteredSites.vue"),
    meta: {
      title: "Explorar Sitios",
    },
  },
  {
    path: "/site/:id",
    name: "SiteDetail",
    component: () => import("../views/SiteDetail.vue"),
    props: true,
    meta: {
      title: "Detalle del Sitio",
    },
  },

  // --- Rutas de Usuario ---
  {
    path: "/perfil",
    name: "UserProfile",
    component: () => import("../views/UserProfile.vue"),
    meta: {
      title: "Mi Perfil",
      requiresAuth: true, // Preparado para futura lógica de auth guards si es necesario
    },
  },

  // --- Rutas de Sistema / Errores ---
  {
    path: "/maintenance",
    name: "Maintenance",
    component: () => import("../views/MaintenancePage.vue"),
    meta: {
      title: "Mantenimiento",
      hidesHeader: true,
    },
  },
  {
    path: "/:pathMatch(.*)*", // Captura rutas no encontradas (404)
    name: "NotFound",
    component: () => import("../views/NotFound.vue"),
    meta: {
      title: "Página no encontrada",
      hidesHeader: true,
    },
  },
];

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  // Comportamiento del scroll al navegar
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition;
    } else {
      return { top: 0 };
    }
  },
});

// Guard global para actualizar el título del documento
router.beforeEach((to, from, next) => {
  const appName = "GECOH";
  document.title = to.meta.title ? `${to.meta.title} | ${appName}` : appName;
  next();
});

export default router;
