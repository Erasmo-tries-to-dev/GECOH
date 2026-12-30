<template>
    <div class="bg-white shadow-sm rounded-lg overflow-hidden">
        <!-- Header -->
        <div class="px-4 py-5 sm:px-6 border-b border-gray-200">
            <h3 class="text-xl leading-6 font-semibold text-gray-900">
                Mis Sitios Favoritos
            </h3>
            <p class="mt-1 max-w-2xl text-sm text-gray-500">
                Listado de los sitios que has guardado.
            </p>
        </div>

        <!-- Loading State -->
        <div v-if="isLoading" class="px-4 py-16 sm:px-6 text-center">
            <div class="flex flex-col items-center text-gray-500">
                <Loader2 class="h-12 w-12 animate-spin" />
                <h4 class="mt-2 text-lg font-semibold text-gray-800">
                    Cargando...
                </h4>
                <p class="mt-1 text-sm">Buscando tus favoritos.</p>
            </div>
        </div>

        <!-- Error State -->
        <div v-else-if="error" class="px-4 py-16 sm:px-6 text-center">
            <div class="flex flex-col items-center text-red-600">
                <AlertTriangle class="h-12 w-12" />
                <h4 class="mt-2 text-lg font-semibold">Ocurrió un error</h4>
                <p class="mt-1 text-sm text-red-500">
                    {{
                        error.message || "No se pudieron cargar tus favoritos."
                    }}
                </p>
                <button
                    @click="handleRetry"
                    class="mt-4 px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 transition-colors"
                >
                    Reintentar
                </button>
            </div>
        </div>

        <!-- Data State -->
        <div v-else-if="favoriteSites && favoriteSites.length > 0">
            <div class="p-4 sm:p-6">
                <!-- Controls -->
                <div class="mb-4 max-w-xs flex items-center">
                    <label
                        for="sortOrder"
                        class="text-sm font-medium text-gray-700 mr-2"
                    >
                        Ordenar por
                    </label>
                    <div class="relative">
                        <select
                            id="sortOrder"
                            v-model="sortOrder"
                            class="block w-full appearance-none rounded-md border border-gray-300 bg-white py-2 pl-3 pr-10 text-base shadow-sm focus:border-amber-500 focus:outline-none focus:ring-1 focus:ring-amber-500 sm:text-sm cursor-pointer"
                        >
                            <option value="desc">Sitios nuevos primeros</option>
                            <option value="asc">Sitios antiguos primero</option>
                        </select>
                        <div
                            class="pointer-events-none absolute inset-y-0 right-0 flex items-center pr-3"
                        >
                            <ChevronDown class="h-5 w-5 text-gray-400" />
                        </div>
                    </div>
                </div>

                <!-- Grid -->
                <div
                    class="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3"
                >
                    <SiteCard
                        v-for="site in favoriteSites"
                        :key="site.id"
                        :site="site"
                        :use-test-images="true"
                    />
                </div>
            </div>

            <!-- Pagination -->
            <nav
                v-if="pagination && pagination.total_pages > 1"
                class="flex items-center justify-between border-t border-gray-200 bg-white px-4 py-3 sm:px-6"
                aria-label="Pagination"
            >
                <div class="flex-1">
                    <p class="text-sm text-gray-700">
                        Página
                        <span class="font-medium">{{ pagination.page }}</span>
                        de
                        <span class="font-medium">{{
                            pagination.total_pages
                        }}</span>
                        <span class="hidden sm:inline">
                            (Total: {{ pagination.total }} sitios)
                        </span>
                    </p>
                </div>
                <div class="flex space-x-3">
                    <button
                        @click="handlePageChange(currentPage - 1)"
                        :disabled="!pagination.has_prev"
                        class="relative inline-flex items-center rounded-md bg-white px-3 py-2 text-sm font-medium text-gray-900 ring-1 ring-inset ring-gray-300 hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-50 transition-colors"
                    >
                        <ChevronLeft class="h-4 w-4" />
                        <span class="ml-2 hidden sm:inline">Anterior</span>
                    </button>
                    <button
                        @click="handlePageChange(currentPage + 1)"
                        :disabled="!pagination.has_next"
                        class="relative inline-flex items-center rounded-md bg-white px-3 py-2 text-sm font-medium text-gray-900 ring-1 ring-inset ring-gray-300 hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-50 transition-colors"
                    >
                        <span class="mr-2 hidden sm:inline">Siguiente</span>
                        <ChevronRight class="h-4 w-4" />
                    </button>
                </div>
            </nav>
        </div>

        <!-- Empty State -->
        <div v-else class="px-4 py-16 sm:px-6 text-center">
            <div class="flex flex-col items-center">
                <HeartOff class="h-12 w-12 text-gray-400" />
                <h4 class="mt-2 text-lg font-semibold text-gray-800">
                    No tienes favoritos
                </h4>
                <p class="mt-1 text-sm text-gray-500">
                    Cuando guardes un sitio como favorito, aparecerá aquí.
                </p>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted, watch } from "vue";
import {
    Loader2,
    AlertTriangle,
    HeartOff,
    ChevronLeft,
    ChevronRight,
    ChevronDown,
} from "lucide-vue-next";
import { useApi } from "@/services/useApi";
import SiteCard from "@/components/sites/SiteCard.vue";

// --- Composables ---
const { fetchData, isLoading, error } = useApi();

// --- State ---
const favoriteSites = ref([]);
const currentPage = ref(1);
const pagination = ref(null);
const sortOrder = ref("desc");

// --- Logic ---

const fetchFavorites = async (page = 1) => {
    if (isLoading.value) return;

    try {
        const url = `/me/favorites?page=${page}&sort=${sortOrder.value}`;
        const response = await fetchData(url);

        favoriteSites.value = response.data || [];

        if (response.meta) {
            const meta = response.meta;
            const totalPages = Math.ceil(meta.total / meta.per_page);

            pagination.value = {
                ...meta,
                total_pages: totalPages,
                has_prev: meta.page > 1,
                has_next: meta.page < totalPages,
            };
            currentPage.value = meta.page;
        } else {
            pagination.value = null;
        }
    } catch (err) {
        // Error is handled by useApi's error ref, but we clear data here
        favoriteSites.value = [];
        pagination.value = null;
    }
};

const handlePageChange = (newPage) => {
    fetchFavorites(newPage);
};

const handleRetry = () => {
    fetchFavorites(currentPage.value);
};

// --- Lifecycle & Watchers ---

onMounted(() => {
    fetchFavorites(1);
});

watch(sortOrder, () => {
    // Reset to page 1 when sorting changes
    fetchFavorites(1);
});
</script>
