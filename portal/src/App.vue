<template>
    <div id="app">
        <Header
            v-if="shouldShowHeader"
            :isLoggedIn="isAuthenticated"
            :userProfileImage="userProfileImage"
            :loginUrl="loginUrl"
            @logout="handleLogout"
        />
        <router-view />
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import Header from "./components/layout/Header.vue";
import { useApi, getLoginUrl } from "./services/useApi";

// --- Composables ---
const route = useRoute();
const router = useRouter();
const { fetchData } = useApi();

// --- State ---
const isAuthenticated = ref(false);
const userProfileImage = ref(null);
const loginUrl = ref(getLoginUrl());

// --- Computed ---
const shouldShowHeader = computed(() => {
    // Muestra el header por defecto, a menos que la ruta especifique lo contrario
    return !route.meta?.hidesHeader;
});

// --- Logic: Authentication ---

const handleLogout = () => {
    localStorage.removeItem("jwt_token");
    isAuthenticated.value = false;
    userProfileImage.value = null;
    router.replace("/");
};

const fetchUserProfileImage = async () => {
    if (!isAuthenticated.value) {
        userProfileImage.value = null;
        return;
    }

    try {
        const data = await fetchData("/auth/me");
        userProfileImage.value = data.picture;
    } catch (err) {
        console.error("Error al obtener la imagen del perfil:", err);
        userProfileImage.value = null;
    }
};

/**
 * Verifica si hay un token en la URL (retorno de OAuth)
 * o si ya existe uno en localStorage.
 */
const initializeAuthentication = async () => {
    const urlParams = new URLSearchParams(window.location.search);
    const tokenFromUrl = urlParams.get("access_token");

    if (tokenFromUrl) {
        // Caso 1: Login exitoso desde proveedor externo
        localStorage.setItem("jwt_token", tokenFromUrl);
        isAuthenticated.value = true;

        // Limpiar la URL sin recargar la página
        router.replace({ path: window.location.pathname });
    } else {
        // Caso 2: Verificar sesión existente
        const tokenFromStorage = localStorage.getItem("jwt_token");
        isAuthenticated.value = !!tokenFromStorage;
    }

    // Si estamos autenticados, cargar datos del usuario
    if (isAuthenticated.value) {
        await fetchUserProfileImage();
    }
};

// --- Lifecycle ---
onMounted(() => {
    initializeAuthentication();
});
</script>
