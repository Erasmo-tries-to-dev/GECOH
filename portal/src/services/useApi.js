import { ref } from "vue";
import router from "../router";

// --- Configuración ---
const ENV_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:5000";
export const API_BASE_URL = `${ENV_BASE_URL}/api`;

// --- Constantes ---
const HTTP_STATUS = {
  NO_CONTENT: 204,
  UNAUTHORIZED: 401,
  MAINTENANCE: 503,
};

const ERROR_CODES = {
  MAINTENANCE: "MAINTENANCE",
  SITE_MAINTENANCE: "SITIO_EN_MANTENIMIENTO",
};

/**
 * Composable para manejo de peticiones HTTP.
 * Centraliza la lógica de autenticación, manejo de errores y estado de carga.
 */
export function useApi() {
  const isLoading = ref(false);
  const error = ref(null);

  /**
   * Genera los headers necesarios, incluyendo el token JWT si existe.
   */
  const getAuthHeaders = (customHeaders = {}) => {
    const token = localStorage.getItem("jwt_token");
    return {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...customHeaders,
    };
  };

  /**
   * Maneja errores específicos de infraestructura (Mantenimiento, Auth).
   */
  const handleCriticalErrors = async (response) => {
    // Caso: Sitio en Mantenimiento (503)
    if (response.status === HTTP_STATUS.MAINTENANCE) {
      const errData = await response.json().catch(() => ({}));

      if (errData.error === ERROR_CODES.MAINTENANCE) {
        const msg = errData.message || "El sitio está en mantenimiento.";

        router.push({
          name: "Maintenance",
          state: { message: msg },
        });

        throw new Error(ERROR_CODES.SITE_MAINTENANCE);
      }
    }

    // Caso: No autorizado (401) - Token expirado o inválido
    if (response.status === HTTP_STATUS.UNAUTHORIZED) {
      localStorage.removeItem("jwt_token");
    }
  };

  /**
   * Función principal para realizar peticiones.
   * @param {string} path - Endpoint relativo (ej: '/users')
   * @param {object} options - Opciones de fetch (method, body, etc.)
   */
  const fetchData = async (path, options = {}) => {
    isLoading.value = true;
    error.value = null;

    const fetchOptions = {
      ...options,
      headers: getAuthHeaders(options.headers),
    };

    try {
      const response = await fetch(`${API_BASE_URL}${path}`, fetchOptions);

      await handleCriticalErrors(response);

      if (!response.ok) {
        const errData = await response.json().catch(() => ({}));
        const customError = new Error(
          errData.message || `HTTP error ${response.status}`,
        );
        customError.status = response.status;
        customError.code = errData.error;
        throw customError;
      }

      if (response.status === HTTP_STATUS.NO_CONTENT) {
        return null;
      }

      return await response.json();
    } catch (err) {
      if (err.message === ERROR_CODES.SITE_MAINTENANCE) {
        error.value = "El sitio está en mantenimiento.";
        return;
      }

      console.error(`API Error [${path}]:`, err);
      error.value = err;
      throw err;
    } finally {
      isLoading.value = false;
    }
  };

  return {
    fetchData,
    isLoading,
    error,
  };
}

/**
 * Helper para obtener la URL de login.
 */
export function getLoginUrl() {
  return `${API_BASE_URL}/login`;
}