<template>
    <div class="bg-white shadow-sm rounded-lg overflow-hidden">
        <!-- Header -->
        <div class="px-4 py-5 sm:px-6 border-b border-gray-200">
            <h3 class="text-xl leading-6 font-semibold text-gray-900">
                Mis Reseñas
            </h3>
            <p class="mt-1 max-w-2xl text-sm text-gray-500">
                Listado de tus contribuciones y su estado.
            </p>
        </div>

        <!-- Loading State -->
        <div v-if="isLoading" class="px-4 py-16 sm:px-6 text-center">
            <div class="flex flex-col items-center text-gray-500">
                <Loader2 class="h-12 w-12 animate-spin" />
                <h4 class="mt-2 text-lg font-semibold text-gray-800">
                    Cargando...
                </h4>
                <p class="mt-1 text-sm">Buscando tus reseñas.</p>
            </div>
        </div>

        <!-- Error State -->
        <div v-else-if="error" class="px-4 py-16 sm:px-6 text-center">
            <div class="flex flex-col items-center text-red-600">
                <AlertTriangle class="h-12 w-12" />
                <h4 class="mt-2 text-lg font-semibold">Ocurrió un error</h4>
                <p class="mt-1 text-sm text-red-500">
                    {{ error.message || "No se pudieron cargar tus reseñas." }}
                </p>
                <button
                    @click="handleRetry"
                    class="mt-4 px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 transition-colors"
                >
                    Reintentar
                </button>
            </div>
        </div>

        <!-- Data List -->
        <div v-else-if="userReviews && userReviews.length > 0">
            <!-- Controls -->
            <div class="p-4 sm:p-6">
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
                            <option value="desc">Más recientes primero</option>
                            <option value="asc">Más antiguos primero</option>
                        </select>
                        <div
                            class="pointer-events-none absolute inset-y-0 right-0 flex items-center pr-3"
                        >
                            <ChevronDown class="h-5 w-5 text-gray-400" />
                        </div>
                    </div>
                </div>
            </div>

            <!-- Reviews List -->
            <ul role="list" class="divide-y divide-gray-200">
                <li
                    v-for="(review, index) in userReviews"
                    :key="review.id || `${review.created_at}-${index}`"
                    class="px-4 py-5 sm:px-6 hover:bg-gray-50/75 transition-colors duration-150"
                >
                    <router-link
                        :to="`/site/${review.site_id}`"
                        class="block w-full"
                    >
                        <div
                            class="flex items-center justify-between flex-wrap gap-2"
                        >
                            <div class="flex items-center space-x-3">
                                <p
                                    class="text-lg font-semibold text-gray-900 truncate"
                                >
                                    {{
                                        review.site?.name || "Sitio desconocido"
                                    }}
                                </p>
                                <div
                                    class="flex items-center space-x-1 text-gray-700"
                                >
                                    <Star
                                        class="h-5 w-5 text-yellow-400 fill-yellow-400"
                                    />
                                    <span class="font-medium">{{
                                        review.rating
                                    }}</span>
                                    <span class="text-sm text-gray-400"
                                        >/ 5</span
                                    >
                                </div>
                            </div>
                            <span
                                class="ml-2 inline-flex items-center px-3 py-0.5 rounded-full text-xs font-medium border"
                                :class="getStatusBadgeClass(review.state)"
                            >
                                {{ review.state }}
                            </span>
                        </div>
                        <p class="mt-3 text-base text-gray-700 leading-relaxed">
                            {{ review.comment }}
                        </p>

                        <div
                            class="mt-3 flex items-center flex-wrap gap-x-5 gap-y-2 text-sm text-gray-500"
                        >
                            <div class="flex items-center space-x-1.5">
                                <MapPin class="h-4 w-4 text-gray-400" />
                                <span>
                                    {{ review.site?.city }},
                                    {{ review.site?.state }}
                                </span>
                            </div>
                            <div class="flex items-center space-x-1.5">
                                <Calendar class="h-4 w-4 text-gray-400" />
                                <span>{{ review.created_at }}</span>
                            </div>
                        </div>
                    </router-link>
                </li>
            </ul>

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
                            (Total: {{ pagination.total }} reseñas)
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
                <Archive class="h-12 w-12 text-gray-400" />
                <h4 class="mt-2 text-lg font-semibold text-gray-800">
                    Aún no tienes reseñas
                </h4>
                <p class="mt-1 text-sm text-gray-500">
                    Cuando escribas una contribución, aparecerá aquí.
                </p>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted, watch } from "vue";
import {
    Star,
    MapPin,
    Calendar,
    Archive,
    Loader2,
    AlertTriangle,
    ChevronLeft,
    ChevronRight,
    ChevronDown,
} from "lucide-vue-next";
import { useApi } from "@/services/useApi";

// --- Composables ---
const { fetchData, isLoading, error } = useApi();

// --- State ---
const userReviews = ref([]);
const currentPage = ref(1);
const pagination = ref(null);
const sortOrder = ref("desc");

// --- Logic ---

const fetchReviews = async (page = 1) => {
    if (isLoading.value) return;

    try {
        const url = `/me/reviews?page=${page}&sort=${sortOrder.value}`;
        const response = await fetchData(url);

        userReviews.value = response.data || [];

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
        console.error("Error fetching user reviews:", err);
        userReviews.value = [];
        pagination.value = null;
    }
};

const handlePageChange = (newPage) => {
    fetchReviews(newPage);
};

const handleRetry = () => {
    fetchReviews(currentPage.value);
};

const getStatusBadgeClass = (state) => {
    const STATUS_STYLES = {
        APROBADA: "bg-green-100 text-green-800 border-green-200",
        PENDIENTE: "bg-blue-100 text-blue-800 border-blue-200",
        RECHAZADA: "bg-red-100 text-red-800 border-red-200",
        DEFAULT: "bg-gray-100 text-gray-800 border-gray-200",
    };

    const key = String(state).toUpperCase();
    return STATUS_STYLES[key] || STATUS_STYLES.DEFAULT;
};

// --- Lifecycle & Watchers ---

onMounted(() => {
    fetchReviews(1);
});

watch(sortOrder, () => {
    fetchReviews(1);
});
</script>
