<template>
    <div class="min-h-screen bg-gray-50 font-sans antialiased pb-10">
        <!-- Notification Section -->
        <div
            v-if="showAuthError"
            :class="{ 'opacity-0': !showNotificationContent }"
            class="fixed top-20 left-1/2 -translate-x-1/2 mt-4 p-4 rounded-lg bg-red-100 border border-red-400 text-red-700 shadow-xl z-50 flex items-center transition-opacity duration-700 ease-out"
        >
            <span class="mr-3 text-lg font-medium">
                🔒 Acceso Denegado: La autenticación fue cancelada o no
                autorizada. Intenta de nuevo.
            </span>
        </div>

        <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <!-- Hero Section -->
            <section class="py-12 text-center bg-gray-50">
                <div class="max-w-2xl mx-auto px-4">
                    <div class="mb-6 flex flex-col items-center">
                        <h2
                            class="text-7xl md:text-8xl font-black tracking-tighter text-transparent bg-clip-text bg-gradient-to-r from-amber-600 to-amber-800 select-none"
                        >
                            GECOH
                        </h2>
                        <p
                            class="mt-2 text-xs md:text-sm font-bold text-gray-400 uppercase tracking-[0.2em]"
                        >
                            <span class="text-amber-700">Ge</span>stión y
                            <span class="text-amber-700">Co</span>laboración de
                            sitios
                            <span class="text-amber-700">H</span>istóricos
                        </p>
                    </div>

                    <h1
                        class="text-2xl md:text-3xl font-bold text-gray-800 tracking-tight mb-3"
                    >
                        Descubre el Patrimonio Argentino
                    </h1>

                    <p
                        class="text-base md:text-lg text-gray-500 leading-relaxed max-w-lg mx-auto"
                    >
                        Explora, valora y comparte los monumentos y sitios que
                        forjaron nuestra historia.
                    </p>

                    <router-link
                        :to="{ name: 'FilteredSites' }"
                        class="mt-8 inline-flex items-center gap-2 px-6 py-2.5 bg-amber-600 text-white text-sm font-semibold rounded-lg shadow-md hover:bg-amber-700 hover:shadow-lg transition-all transform hover:-translate-y-0.5 focus:outline-none focus:ring-2 focus:ring-amber-500 focus:ring-offset-1"
                    >
                        <LocateFixed class="w-4 h-4" />
                        <span>Explorar Sitios Cercanos</span>
                    </router-link>
                </div>
            </section>

            <hr class="my-8 border-gray-200" />

            <!-- Top Rated Section -->
            <div
                v-if="isLoadingRated"
                class="p-6 text-center text-xl text-amber-800"
            >
                Cargando mejor puntuados... ⏳
            </div>

            <div
                v-else-if="errorRated"
                class="p-6 text-center text-xl text-red-600 border border-red-300 bg-red-50 rounded-lg"
            >
                Error al cargar mejor puntuados
            </div>

            <div v-else>
                <div class="flex justify-between items-baseline mb-4">
                    <h2
                        class="text-xl font-extrabold text-gray-800 border-b-2 border-amber-400 pb-1"
                    >
                        Mejor puntuados
                    </h2>
                    <RouterLink
                        :to="{
                            path: '/filter',
                            query: { order_by: 'average_rating' },
                        }"
                        class="text-sm font-medium text-amber-600 hover:text-amber-800 transition-colors"
                    >
                        Ver Todos &rarr;
                    </RouterLink>
                </div>
                <SiteList :data="topRatedSites" :isHomepage="true" />
            </div>

            <hr class="my-8 border-gray-200" />

            <!-- Recently Added Section -->
            <div
                v-if="isLoadingAdded"
                class="p-6 text-center text-xl text-amber-800"
            >
                Cargando recientemente agregados... ⏳
            </div>

            <div
                v-else-if="errorAdded"
                class="p-6 text-center text-xl text-red-600 border border-red-300 bg-red-50 rounded-lg"
            >
                Error al cargar recientemente agregados
            </div>

            <div v-else>
                <div class="flex justify-between items-baseline mb-4">
                    <h2
                        class="text-xl font-extrabold text-gray-800 border-b-2 border-amber-400 pb-1"
                    >
                        Recientemente agregados
                    </h2>
                    <RouterLink
                        :to="{
                            path: '/filter',
                            query: { order_by: 'created_at' },
                        }"
                        class="text-sm font-medium text-amber-600 hover:text-amber-800 transition-colors"
                    >
                        Ver Todos &rarr;
                    </RouterLink>
                </div>
                <SiteList :data="recentlyAddedSites" :isHomepage="true" />
            </div>

            <hr class="my-8 border-gray-200" />

            <!-- Favorites Section -->
            <div v-if="shouldShowFavorites">
                <div
                    v-if="isLoadingFavorites"
                    class="p-6 text-center text-xl text-amber-800"
                >
                    Cargando tus favoritos... ⏳
                </div>

                <div
                    v-else-if="errorFavorites"
                    class="p-6 text-center text-xl text-red-600 border border-red-300 bg-red-50 rounded-lg"
                >
                    Error al cargar tus favoritos
                </div>

                <div v-else-if="favoriteSites.length >= 1">
                    <div class="flex justify-between items-baseline mb-4">
                        <h2
                            class="text-xl font-extrabold text-gray-800 border-b-2 border-amber-400 pb-1"
                        >
                            Tus favoritos
                        </h2>
                        <RouterLink
                            to="/perfil"
                            class="text-sm font-medium text-amber-600 hover:text-amber-800 transition-colors"
                        >
                            Ver Todos &rarr;
                        </RouterLink>
                    </div>
                    <SiteList :data="favoriteSites" :isHomepage="true" />
                </div>
            </div>
        </main>
    </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick, computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { LocateFixed } from "lucide-vue-next";
import SiteList from "@/components/sites/ListSites.vue";
import { useApi } from "@/services/useApi.js";

// --- Composables ---
const route = useRoute();
const router = useRouter();
const { fetchData } = useApi();

// --- State: Notifications ---
const showAuthError = ref(false);
const showNotificationContent = ref(false);
const notificationTimeoutId = ref(null);
const FADE_DURATION = 700;

// --- State: Top Rated Sites ---
const topRatedSites = ref([]);
const isLoadingRated = ref(false);
const errorRated = ref(null);

// --- State: Recently Added Sites ---
const recentlyAddedSites = ref([]);
const isLoadingAdded = ref(false);
const errorAdded = ref(null);

// --- State: Favorites ---
const favoriteSites = ref([]);
const isLoadingFavorites = ref(false);
const errorFavorites = ref(null);

// --- Computed ---
const shouldShowFavorites = computed(() => {
    // Muestra la sección si hay datos, si está cargando o si hubo error (para mostrar el mensaje de error)
    // Oculta solo si terminó de cargar sin error y el array está vacío (o null)
    if (!localStorage.getItem("jwt_token")) return false;

    if (isLoadingFavorites.value || errorFavorites.value) return true;
    return favoriteSites.value && favoriteSites.value.length > 0;
});

// --- Logic: Data Fetching ---

/**
 * Carga todos los datos del dashboard en paralelo.
 * Usamos Promise.allSettled para que un fallo en una sección no bloquee las otras.
 */
const loadDashboardData = async () => {
    isLoadingRated.value = true;
    isLoadingAdded.value = true;
    isLoadingFavorites.value = true;

    const [ratedResult, addedResult, favoritesResult] =
        await Promise.allSettled([
            fetchData("/sites/top-rated"),
            fetchData("/sites/recently-added"),
            fetchData("/me/favorites"),
        ]);

    processRatedResult(ratedResult);
    processAddedResult(addedResult);
    processFavoritesResult(favoritesResult);
};

const processRatedResult = (result) => {
    isLoadingRated.value = false;
    if (result.status === "fulfilled") {
        topRatedSites.value = result.value.data;
    } else {
        errorRated.value = result.reason.message || "Error desconocido";
    }
};

const processAddedResult = (result) => {
    isLoadingAdded.value = false;
    if (result.status === "fulfilled") {
        recentlyAddedSites.value = result.value.data;
    } else {
        errorAdded.value = result.reason.message || "Error desconocido";
    }
};

const processFavoritesResult = (result) => {
    isLoadingFavorites.value = false;
    if (result.status === "fulfilled") {
        favoriteSites.value = result.value.data;
    } else {
        errorFavorites.value = result.reason.message || "Error desconocido";
    }
};

// --- Logic: Notifications ---

const handleAuthNotification = () => {
    const errorQuery = route.query.error;

    if (errorQuery === "access_denied") {
        showAuthError.value = true;

        nextTick(() => {
            showNotificationContent.value = true;
        });

        // Ocultar contenido visualmente
        setTimeout(() => {
            showNotificationContent.value = false;
        }, 4300);

        // Remover del DOM
        notificationTimeoutId.value = setTimeout(() => {
            showAuthError.value = false;
        }, 4300 + FADE_DURATION);

        // Limpiar URL
        router.replace({ query: {} }).catch(() => {});
    }
};

// --- Lifecycle ---

onMounted(() => {
    loadDashboardData();
    handleAuthNotification();
});

onBeforeUnmount(() => {
    if (notificationTimeoutId.value) {
        clearTimeout(notificationTimeoutId.value);
    }
});
</script>
