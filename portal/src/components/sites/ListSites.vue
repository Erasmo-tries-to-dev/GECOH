<template>
    <div class="my-6 px-4">
        <!-- Header Section (Conditional) -->
        <div v-if="title" class="flex items-center justify-between mb-4">
            <h2
                class="text-xl font-extrabold text-gray-800 border-b-2 border-amber-400 pb-1"
            >
                {{ title }}
            </h2>

            <router-link
                v-if="viewAllLink"
                :to="viewAllLink"
                class="text-sm font-semibold text-amber-600 hover:text-amber-700 hover:underline transition-colors"
            >
                Ver todos
            </router-link>
        </div>

        <!-- Grid Section -->
        <div
            v-if="data.length > 0"
            :class="[
                'grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6',
                isHomepage ? 'xl:grid-cols-4' : 'xl:grid-cols-3',
            ]"
        >
            <SiteCard
                v-for="site in data"
                :key="site.id"
                :site="site"
                class="w-full"
                :use-test-images="true"
            />
        </div>

        <!-- Empty State -->
        <div
            v-else
            class="flex items-center justify-center py-16 bg-gray-50/50 rounded-lg border border-dashed border-gray-200"
        >
            <p class="text-gray-500 italic">No hay sitios disponibles.</p>
        </div>

        <!-- Pagination Footer -->
        <footer
            v-if="totalPages > 1"
            class="flex items-center justify-between mt-8 pt-4 border-t border-gray-200"
        >
            <button
                @click="handlePageChange(page - 1)"
                :disabled="page <= 1"
                class="inline-flex items-center gap-2 px-3 py-1.5 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
                <ChevronLeft class="w-4 h-4" />
                <span class="hidden md:block">Anterior</span>
            </button>

            <span class="text-sm text-gray-600">
                <span class="hidden md:inline">Página </span>
                <strong> {{ page }} </strong>
                de
                <strong> {{ totalPages }} </strong>
            </span>

            <button
                @click="handlePageChange(page + 1)"
                :disabled="page >= totalPages"
                class="inline-flex items-center gap-2 px-3 py-1.5 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
                <span class="hidden md:block">Siguiente</span>
                <ChevronRight class="w-4 h-4" />
            </button>
        </footer>
    </div>
</template>

<script setup>
import { ChevronLeft, ChevronRight } from "lucide-vue-next";
import SiteCard from "./SiteCard.vue";

// --- Props ---
const props = defineProps({
    title: {
        type: String,
        default: "",
    },
    data: {
        type: Array,
        default: () => [],
    },
    viewAllLink: {
        type: [String, Object],
        default: null,
    },
    page: {
        type: Number,
        default: 1,
    },
    totalPages: {
        type: Number,
        default: 1,
    },
    isHomepage: {
        type: Boolean,
        default: false,
    },
});

// --- Emits ---
const emit = defineEmits(["page-change"]);

// --- Logic ---
const handlePageChange = (newPage) => {
    if (newPage >= 1 && newPage <= props.totalPages) {
        emit("page-change", newPage);
    }
};
</script>
