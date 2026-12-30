<template>
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <!-- Header -->
        <div class="flex items-center gap-3 mb-6">
            <MapIcon class="w-8 h-8 text-gray-700" />
            <h1 class="text-3xl font-bold text-gray-900">
                Explorar Sitios Históricos
            </h1>
        </div>

        <!-- Loading State -->
        <FilteredSitesSkeleton v-if="isLoading" />

        <!-- Error State -->
        <div
            v-else-if="error"
            class="flex flex-col justify-center items-center h-96 text-red-600 bg-red-50 p-6 rounded-lg"
        >
            <AlertTriangle class="w-12 h-12 mb-4" />
            <h3 class="text-xl font-semibold">Error al cargar los datos</h3>
            <p class="text-gray-700 mt-2">
                Por favor, intenta nuevamente más tarde.
            </p>
        </div>

        <!-- Content Grid -->
        <div v-else class="grid grid-cols-1 lg:grid-cols-12 gap-5">
            <!-- Left Column: Map & Links -->
            <div class="lg:col-span-5 mt-10">
                <div class="lg:top-8">
                    <SiteMap
                        :sites="filteredSites"
                        class="w-full h-[400px] lg:h-[600px] rounded-lg shadow-md"
                        :clickEnable="true"
                        :lat="currentLat"
                        :lon="currentLng"
                        @mapClick="handleMapClick"
                    />
                </div>

                <!-- Interest Links Section -->
                <div
                    class="mt-6 bg-white rounded-lg shadow-md border border-gray-200 lg:p-5"
                >
                    <button
                        type="button"
                        @click="toggleLinksSection"
                        class="w-full flex justify-between items-center p-5 lg:p-0 lg:pointer-events-none"
                    >
                        <h3 class="text-lg font-semibold text-gray-800">
                            Enlaces de Interés
                        </h3>
                        <ChevronDown
                            class="w-5 h-5 text-gray-500 transition-transform lg:hidden"
                            :class="{ 'rotate-180': isLinksSectionOpen }"
                        />
                    </button>

                    <ul
                        class="space-y-3 lg:block px-5 pb-5 lg:p-0"
                        :class="{
                            block: isLinksSectionOpen,
                            hidden: !isLinksSectionOpen,
                        }"
                    >
                        <li
                            class="border-b border-gray-200 mb-3 hidden lg:block"
                        ></li>

                        <li
                            v-for="(link, index) in INTEREST_LINKS"
                            :key="index"
                        >
                            <a
                                :href="link.url"
                                target="_blank"
                                rel="noopener noreferrer"
                                class="text-blue-600 hover:text-blue-800 hover:underline transition-colors text-sm"
                            >
                                {{ link.label }}
                            </a>
                        </li>
                    </ul>
                </div>
            </div>

            <!-- Right Column: Results List -->
            <div class="lg:col-span-7">
                <div
                    v-if="filteredSites.length === 0"
                    class="flex flex-col justify-center items-center h-96 text-gray-600 bg-gray-50 p-6 rounded-lg"
                >
                    <SearchX class="w-12 h-12 mb-4" />
                    <h3 class="text-xl font-semibold">
                        No se encontraron resultados
                    </h3>
                    <p class="text-gray-700 mt-2">
                        Intenta ajustar los filtros de búsqueda.
                    </p>
                </div>

                <div v-else>
                    <ListSites
                        :data="filteredSites"
                        :page="currentPage"
                        :totalPages="totalPages"
                        @page-change="handlePageChange"
                    />
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import {
    Map as MapIcon,
    AlertTriangle,
    SearchX,
    ChevronDown,
} from "lucide-vue-next";
import { useApi } from "../services/useApi";

// Components
import FilteredSitesSkeleton from "@/components/common/skeletons/FilteredSitesSkeleton.vue";
import ListSites from "@/components/sites/ListSites.vue";
import SiteMap from "@/components/sites/SiteMap.vue";

// --- Constants ---
const INTEREST_LINKS = [
    {
        label: "Patrimonio Cultural Argentino (Oficial)",
        url: "https://www.argentina.gob.ar/cultura/patrimonio-cultural",
    },
    {
        label: "Comisión Nacional de Monumentos",
        url: "https://www.argentina.gob.ar/capital-humano/cultura/monumentos",
    },
    {
        label: "Sitios Patrimonio Mundial (UNESCO Argentina)",
        url: "https://whc.unesco.org/es/statesparties/ar",
    },
    {
        label: "Directorio de Museos Nacionales",
        url: "https://www.argentina.gob.ar/cultura/museos-institutos/museos",
    },
    {
        label: "Museo Histórico Nacional",
        url: "https://museohistoriconacional.cultura.gob.ar/",
    },
    {
        label: "Museo del Cabildo y la Revolución de Mayo",
        url: "https://cabildonacional.cultura.gob.ar/",
    },
    {
        label: "Casa Histórica de la Independencia (Tucumán)",
        url: "https://casadelaindependencia.cultura.gob.ar/",
    },
    {
        label: "Museos Históricos (Turismo CABA)",
        url: "https://turismo.buenosaires.gob.ar/es/categoria-general/museos-hist%C3%B3ricos-y-etnogr%C3%A1ficos",
    },
    {
        label: "Museo Nacional de Bellas Artes",
        url: "https://www.bellasartes.gob.ar/",
    },
    {
        label: "Dirección de Bienes y Sitios Culturales",
        url: "https://www.argentina.gob.ar/cultura/patrimonio/bienes-y-sitios",
    },
];

// --- Composables ---
const route = useRoute();
const router = useRouter();
const { fetchData, isLoading, error } = useApi();

// --- State: Data & Pagination ---
const filteredSites = ref([]);
const currentPage = ref(1);
const totalPages = ref(1);
const totalSites = ref(0);

// --- State: Map & UI ---
const currentLat = ref(null);
const currentLng = ref(null);
const isLinksSectionOpen = ref(false);

// --- Logic: Data Fetching ---

const fetchSites = async () => {
    // Sync local state with URL params
    currentLat.value = route.query.lat ? parseFloat(route.query.lat) : null;
    currentLng.value = route.query.lng ? parseFloat(route.query.lng) : null;

    const queryParams = new URLSearchParams(route.query);

    // Ensure page param exists
    if (!route.query.page) {
        queryParams.set("page", "1");
    }

    try {
        const response = await fetchData(`/sites?${queryParams.toString()}`);

        filteredSites.value = response.data || [];

        if (response.meta) {
            currentPage.value = route.query.page
                ? parseInt(route.query.page)
                : response.meta.current_page;
            totalPages.value = Math.ceil(
                response.meta.total / response.meta.per_page,
            );
            totalSites.value = response.meta.total;
        } else {
            resetPagination();
        }
    } catch (e) {
        // Error is handled by useApi state, but we clear list
        filteredSites.value = [];
    }
};

const resetPagination = () => {
    currentPage.value = 1;
    totalPages.value = 1;
};

// --- Logic: User Interaction ---

const handleMapClick = (coords) => {
    router.push({
        query: {
            ...route.query,
            lat: coords.lat,
            lng: coords.lng,
            page: 1, // Reset page on location change
        },
    });
};

const handlePageChange = (page) => {
    currentPage.value = page;
    router.push({
        query: {
            ...route.query,
            page: page,
        },
    });
};

const toggleLinksSection = () => {
    isLinksSectionOpen.value = !isLinksSectionOpen.value;
};

// --- Logic: Initialization & Geolocation ---

const hasActiveFilters = (query) => {
    const locationExists = query.lat && query.lng;
    const filtersExist =
        query.province ||
        query.city ||
        query.name ||
        query.description ||
        query.year_from ||
        query.order_by ||
        query.tags;
    return locationExists || filtersExist;
};

const requestUserLocation = () => {
    if (!navigator.geolocation) {
        fetchSites(); // Fallback if not supported
        return;
    }

    navigator.geolocation.getCurrentPosition(
        (position) => {
            router.push({
                query: {
                    ...route.query,
                    lat: position.coords.latitude,
                    lng: position.coords.longitude,
                    page: 1,
                },
            });
        },
        (err) => {
            // Fallback on error (denied or timeout)
            fetchSites();
        },
    );
};

const initializeView = () => {
    if (hasActiveFilters(route.query)) {
        fetchSites();
    } else {
        requestUserLocation();
    }
};

// --- Lifecycle ---

onMounted(() => {
    initializeView();
});

// Watch for URL changes to trigger fetch automatically
watch(
    () => route.query,
    () => {
        fetchSites();
    },
);
</script>
