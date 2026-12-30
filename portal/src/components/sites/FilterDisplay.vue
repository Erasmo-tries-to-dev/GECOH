<template>
    <div class="flex w-full items-center">
        <div
            class="relative w-full md:w-auto pt-2 sm:pt-0 sm:mr-4 mb-2 md:mb-0"
        >
            <!-- Mobile Search Button -->
            <button
                @click="handleApplyFilters"
                class="flex items-center justify-center md:hidden w-full px-4 py-2.5 bg-amber-600 text-white font-semibold rounded-lg hover:bg-amber-700 focus:outline-none focus:ring-2 focus:ring-amber-500 focus:ring-opacity-70 mb-2 transition-transform duration-200 hover:scale-105"
            >
                <Search class="w-5 h-5" :stroke-width="1.5" />
                <span class="ml-2">Buscar</span>
            </button>

            <!-- Toggle Filters Button -->
            <button
                @click="toggleFilters"
                class="flex items-center space-x-2 px-4 py-2.5 bg-amber-600 text-white font-semibold rounded-lg hover:bg-amber-700 focus:outline-none focus:ring-2 focus:ring-amber-500 focus:ring-opacity-70 transition-transform duration-200 hover:scale-105 w-full md:w-auto justify-center"
                title="Filtros"
                :aria-expanded="isFilterOpen.toString()"
            >
                <Filter class="w-5 h-5" :stroke-width="1.5" />
                <span class="md:hidden">Filtros</span>
                <ChevronDown
                    class="w-4 h-4 transition-transform duration-200"
                    :class="{ 'rotate-180': isFilterOpen }"
                />
            </button>

            <!-- Dropdown Filters Panel -->
            <Transition
                enter-active-class="transition duration-200 ease-out"
                enter-from-class="transform -translate-y-2 opacity-0"
                enter-to-class="transform translate-y-0 opacity-100"
                leave-active-class="transition duration-150 ease-in"
                leave-from-class="transform translate-y-0 opacity-100"
                leave-to-class="transform -translate-y-2 opacity-0"
            >
                <div
                    v-show="isFilterOpen"
                    class="absolute mt-2 rounded-md shadow-lg bg-white ring-1 ring-black ring-opacity-5 z-30 p-4 max-h-[70vh] overflow-y-auto space-y-6 w-[90vw] max-w-md left-1/2 -translate-x-1/2 md:w-96 md:max-w-none md:left-0 md:-translate-x-0"
                >
                    <!-- Loading / Error States -->
                    <div v-if="isLoading" class="text-sm text-gray-500">
                        Cargando filtros...
                    </div>
                    <div v-else-if="error" class="text-sm text-red-600">
                        Error al cargar filtros.
                    </div>

                    <!-- Filters Content -->
                    <div v-else class="space-y-6">
                        <div
                            class="flex justify-between items-center pb-2 border-b border-gray-100"
                        >
                            <h3 class="text-lg font-bold text-gray-900">
                                Opciones de Búsqueda
                            </h3>
                            <button
                                @click="handleClearFilters"
                                title="Limpiar todos los filtros"
                                class="flex items-center space-x-1 p-1 text-sm text-gray-500 hover:text-amber-600 transition-colors duration-150"
                            >
                                <RotateCcw class="w-4 h-4" />
                                <span class="hidden sm:inline">Limpiar</span>
                            </button>
                        </div>

                        <!-- Province Filter -->
                        <div class="p-3 rounded-md bg-gray-50">
                            <label
                                class="block text-sm font-medium text-gray-800"
                                >Provincia</label
                            >
                            <select
                                v-model="selectedProvinceId"
                                class="mt-1 block w-full px-3 py-2 text-gray-800 border border-gray-300 rounded-md bg-white focus:outline-none focus:ring-amber-500 focus:border-amber-500"
                            >
                                <option value="">Todas las provincias</option>
                                <option
                                    v-for="province in provinces"
                                    :key="province.id"
                                    :value="province.id"
                                >
                                    {{ province.name }}
                                </option>
                            </select>
                        </div>

                        <!-- City Filter -->
                        <div class="p-3 rounded-md bg-gray-50">
                            <label
                                class="block text-sm font-medium text-gray-800"
                                >Ciudad</label
                            >
                            <select
                                v-model="selectedCityId"
                                class="mt-1 block w-full px-3 py-2 text-gray-800 border border-gray-300 rounded-md bg-white focus:outline-none focus:ring-amber-500 focus:border-amber-500"
                            >
                                <option value="">Todas las ciudades</option>
                                <option
                                    v-for="city in filteredCities"
                                    :key="city.id"
                                    :value="city.id"
                                >
                                    {{ city.name }}
                                </option>
                            </select>
                        </div>

                        <!-- Year Range Filter -->
                        <div class="p-3 rounded-md bg-gray-50">
                            <label
                                class="block text-sm font-medium text-gray-800 mb-2"
                                >Año de apertura</label
                            >
                            <div class="flex-col space-x-2 md:flex-row md:flex">
                                <!-- From Year -->
                                <div class="flex-1">
                                    <label class="text-xs text-gray-700"
                                        >Desde: {{ yearFrom || "--" }}</label
                                    >
                                    <input
                                        type="range"
                                        min="1900"
                                        :max="currentYear"
                                        v-model.number="yearFrom"
                                        @mousedown="handleStartDragFrom"
                                        @touchstart="handleStartDragFrom"
                                        @change="handleEndDragFrom"
                                        class="w-full mt-1"
                                    />
                                    <div
                                        class="flex justify-between text-xs text-gray-500"
                                    >
                                        <span>1900</span>
                                        <span>{{ currentYear }}</span>
                                    </div>
                                </div>

                                <!-- To Year -->
                                <div
                                    class="flex-1 transition-opacity"
                                    :class="{
                                        'opacity-50 pointer-events-none cursor-not-allowed':
                                            !isYearToEnabled,
                                        'opacity-100 pointer-events-auto':
                                            isYearToEnabled,
                                    }"
                                >
                                    <label class="text-xs text-gray-700">
                                        Hasta: {{ yearTo || "--" }}
                                    </label>
                                    <input
                                        v-if="!isYearToEnabled"
                                        type="range"
                                        :min="committedYearFrom"
                                        :max="currentYear"
                                        :value="null"
                                        disabled
                                        class="w-full mt-1"
                                    />
                                    <input
                                        v-else
                                        type="range"
                                        :min="committedYearFrom"
                                        :max="currentYear"
                                        v-model.number="yearTo"
                                        class="w-full mt-1"
                                    />
                                    <div
                                        class="flex justify-between text-xs text-gray-500"
                                    >
                                        <span>{{ committedYearFrom }}</span>
                                        <span>{{ currentYear }}</span>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <!-- Sort Order -->
                        <div class="p-3 rounded-md bg-gray-50">
                            <label
                                class="block text-sm font-medium text-gray-800"
                                >Ordenar por</label
                            >
                            <select
                                v-model="orderBy"
                                class="mt-1 block w-full px-3 py-2 text-gray-800 border border-gray-300 rounded-md bg-white focus:outline-none focus:ring-amber-500 focus:border-amber-500"
                            >
                                <option value="name">Nombre</option>
                                <option value="created_at">
                                    Fecha de Creación
                                </option>
                                <option value="average_rating">
                                    Valoración
                                </option>
                            </select>
                            <div class="flex space-x-2 mt-2 justify-center">
                                <button
                                    :class="
                                        order === 'asc'
                                            ? 'bg-amber-600 text-white'
                                            : 'bg-gray-200 text-gray-700'
                                    "
                                    class="px-3 py-1 rounded-md transition-colors"
                                    @click="order = 'asc'"
                                >
                                    Ascendente
                                </button>
                                <button
                                    :class="
                                        order === 'desc'
                                            ? 'bg-amber-600 text-white'
                                            : 'bg-gray-200 text-gray-700'
                                    "
                                    class="px-3 py-1 rounded-md transition-colors"
                                    @click="order = 'desc'"
                                >
                                    Descendente
                                </button>
                            </div>
                        </div>

                        <!-- Favorites Filter (Auth only) -->
                        <div
                            v-if="isAuthenticated"
                            class="p-3 rounded-md bg-gray-50"
                        >
                            <div class="flex items-center justify-between">
                                <label
                                    for="favorites"
                                    class="block text-sm font-medium text-gray-800"
                                >
                                    Mostrar solo favoritos
                                </label>
                                <input
                                    id="favorites"
                                    type="checkbox"
                                    v-model="isFavorite"
                                    class="h-4 w-4 text-amber-600 border-gray-300 rounded focus:ring-amber-500"
                                />
                            </div>
                        </div>

                        <!-- Tags Filter -->
                        <div class="p-3 rounded-md bg-gray-50">
                            <label
                                class="block text-sm font-medium text-gray-800"
                                >Etiquetas</label
                            >
                            <div class="mt-1 flex space-x-2">
                                <select
                                    v-model="selectedTagId"
                                    class="block w-full px-3 py-2 text-gray-800 border border-gray-300 rounded-md bg-white focus:outline-none focus:ring-amber-500 focus:border-amber-500"
                                >
                                    <option value="">
                                        Seleccionar etiquetas...
                                    </option>
                                    <option
                                        v-for="tag in availableTags"
                                        :key="tag.id"
                                        :value="tag.id"
                                    >
                                        {{ tag.name }}
                                    </option>
                                </select>
                                <button
                                    @click="handleAddTag"
                                    class="px-3 py-2 bg-amber-600 text-white font-semibold rounded-lg hover:bg-amber-700 text-sm"
                                >
                                    Añadir
                                </button>
                            </div>
                            <div
                                v-if="chosenTags.length > 0"
                                class="mt-3 flex flex-wrap gap-2"
                            >
                                <span
                                    v-for="tag in chosenTags"
                                    :key="tag.id"
                                    class="flex items-center bg-amber-50 text-amber-900 text-sm font-medium px-2.5 py-0.5 rounded-full transition-all duration-200 hover:bg-amber-100"
                                >
                                    {{ tag.name }}
                                    <button
                                        @click="handleRemoveTag(tag)"
                                        class="ml-1.5 hover:text-amber-700"
                                    >
                                        &times;
                                    </button>
                                </span>
                            </div>
                        </div>
                    </div>
                </div>
            </Transition>
        </div>

        <!-- Desktop Search Bar -->
        <div class="flex space-x-2 w-full max-w-lg">
            <div class="relative w-full">
                <SearchBar v-model="searchText" @search="handleApplyFilters" />
            </div>

            <button
                @click="handleApplyFilters"
                class="hidden md:block w-auto px-4 py-2.5 bg-amber-600 text-white font-semibold rounded-lg hover:bg-amber-700 focus:outline-none focus:ring-2 focus:ring-amber-500 focus:ring-opacity-70"
            >
                <Search class="w-5 h-5" :stroke-width="1.5" />
            </button>
        </div>
    </div>
</template>

<script setup>
import { ref, watch, onMounted } from "vue";
import { useRouter, useRoute } from "vue-router";
import { Filter, ChevronDown, Search, RotateCcw } from "lucide-vue-next";
import SearchBar from "@/components/layout/SearchBar.vue";
import { useApi } from "@/services/useApi";

// --- Composables ---
const router = useRouter();
const route = useRoute();
const { fetchData, isLoading, error } = useApi();

// --- State: UI ---
const isFilterOpen = ref(false);
const isAuthenticated = ref(false);

// --- State: Data ---
const provinces = ref([]);
const allCities = ref([]);
const filteredCities = ref([]);
const availableTags = ref([]);

// --- State: Filter Values ---
const selectedProvinceId = ref("");
const selectedCityId = ref("");
const searchText = ref("");
const orderBy = ref("name");
const order = ref("asc");
const isFavorite = ref(false);

// --- State: Tags Logic ---
const selectedTagId = ref("");
const chosenTags = ref([]);

// --- State: Year Slider Logic ---
const currentYear = new Date().getFullYear();
const yearFrom = ref(null);
const yearTo = ref(null);
const committedYearFrom = ref(1900);
const isYearToEnabled = ref(false);
const isDraggingFrom = ref(false);

// --- Logic: Initialization ---

const checkAuth = () => {
    const token = localStorage.getItem("jwt_token");
    isAuthenticated.value = !!token;
};

const fetchFilterData = async () => {
    try {
        const [citiesData, provincesData, tagsData] = await Promise.all([
            fetchData("/cities"),
            fetchData("/states"),
            fetchData("/tags"),
        ]);
        allCities.value = citiesData;
        filteredCities.value = citiesData; // Inicialmente todas
        provinces.value = provincesData;
        availableTags.value = tagsData;
    } catch (e) {
        console.error("Error al cargar datos de filtros:", e);
    }
};

// --- Logic: Actions ---

const toggleFilters = () => {
    isFilterOpen.value = !isFilterOpen.value;
};

const handleAddTag = () => {
    if (!selectedTagId.value) return;

    const tagToAdd = availableTags.value.find(
        (t) => t.id === selectedTagId.value,
    );

    if (tagToAdd && !chosenTags.value.some((t) => t.id === tagToAdd.id)) {
        chosenTags.value.push(tagToAdd);
    }
    selectedTagId.value = "";
};

const handleRemoveTag = (tagToRemove) => {
    chosenTags.value = chosenTags.value.filter(
        (tag) => tag.id !== tagToRemove.id,
    );
};

const handleClearFilters = () => {
    selectedProvinceId.value = "";
    selectedCityId.value = "";
    yearFrom.value = null;
    yearTo.value = null;
    committedYearFrom.value = 1900;
    isYearToEnabled.value = false;
    isFavorite.value = false;
    selectedTagId.value = "";
    chosenTags.value = [];
    searchText.value = "";
    orderBy.value = "name";
    order.value = "asc";

    if (route.name === "FilteredSites") {
        router.push({ name: "FilteredSites", query: {} });
    }
    isFilterOpen.value = false;
};

const handleApplyFilters = () => {
    const query = {};

    // Mantener geolocalización si existe
    if (route.query.lat && route.query.lng) {
        query.lat = route.query.lat;
        query.lng = route.query.lng;
    }

    if (selectedProvinceId.value) query.province = selectedProvinceId.value;
    if (selectedCityId.value) query.city = selectedCityId.value;
    if (yearFrom.value) query.year_from = yearFrom.value;
    if (yearTo.value) query.year_to = yearTo.value;

    if (searchText.value) {
        query.name = searchText.value;
        query.description = searchText.value;
    }

    if (isFavorite.value) {
        query.is_favorite = true;
    }

    if (orderBy.value) query.order_by = orderBy.value;

    if (chosenTags.value.length > 0) {
        query.tags = chosenTags.value.map((tag) => tag.id).join(",");
    }

    query.order = order.value;

    isFilterOpen.value = false;
    router.push({ name: "FilteredSites", query });
};

// --- Logic: Year Slider ---

const handleStartDragFrom = () => {
    isDraggingFrom.value = true;
    isYearToEnabled.value = false;
    yearTo.value = null;
};

const handleEndDragFrom = () => {
    isDraggingFrom.value = false;
    isYearToEnabled.value = true;
    committedYearFrom.value = yearFrom.value || 1900;

    if (yearTo.value && yearTo.value < yearFrom.value) {
        yearTo.value = null;
    }
};

// --- Watchers ---

// Filtrado en cascada Provincia -> Ciudad
watch(selectedProvinceId, (newProvinceId) => {
    if (!newProvinceId) {
        filteredCities.value = allCities.value;
    } else {
        filteredCities.value = allCities.value.filter(
            (city) => city.state_id === newProvinceId,
        );
        selectedCityId.value = "";
    }
});

// Lógica de consistencia de años
watch(yearFrom, (newValue) => {
    if (!newValue) {
        yearTo.value = null;
        isYearToEnabled.value = false;
        committedYearFrom.value = 1900;
    }
});

watch(yearTo, (newValue) => {
    if (newValue && yearFrom.value && newValue < yearFrom.value) {
        yearTo.value = yearFrom.value;
    }
});

// --- Lifecycle ---

onMounted(() => {
    checkAuth();
    fetchFilterData();
});
</script>

<style scoped>
/* Custom styles for range inputs as Tailwind doesn't support browser pseudo-elements natively */
input[type="range"] {
    -webkit-appearance: none;
    height: 6px;
    background: #d1d5db;
    border-radius: 3px;
}

input[type="range"]::-webkit-slider-thumb {
    -webkit-appearance: none;
    width: 16px;
    height: 16px;
    background: #f59e0b;
    border-radius: 50%;
    cursor: pointer;
    border: none;
    margin-top: -5px;
}

input[type="range"]::-moz-range-thumb {
    width: 16px;
    height: 16px;
    background: #f59e0b;
    border-radius: 50%;
    cursor: pointer;
    border: none;
}
</style>
