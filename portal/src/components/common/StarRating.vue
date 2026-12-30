<template>
    <div class="flex items-center" aria-label="Calificación de estrellas">
        <!-- Stars Container -->
        <div class="flex items-center gap-0.5">
            <Star
                v-for="index in 5"
                :key="index"
                class="w-5 h-5 transition-colors duration-200"
                :class="getStarClasses(index)"
                :fill="shouldFillStar(index) ? 'currentColor' : 'none'"
            />
        </div>

        <!-- Review Count (Optional) -->
        <span v-if="showCount" class="text-sm text-gray-600 ml-2 font-medium">
            ({{ reviewCount }} reseñas)
        </span>
    </div>
</template>

<script setup>
import { Star } from "lucide-vue-next";

// --- Props ---
const props = defineProps({
    rating: {
        type: Number,
        default: 0,
    },
    showCount: {
        type: Boolean,
        default: false,
    },
    reviewCount: {
        type: Number,
        default: 0,
    },
});

// --- Logic ---

/**
 * Determina si la estrella debe estar rellena (activa)
 */
const shouldFillStar = (index) => {
    return index <= props.rating;
};

/**
 * Retorna las clases de color basadas en el estado de la estrella
 */
const getStarClasses = (index) => {
    return shouldFillStar(index) ? "text-amber-500" : "text-gray-300";
};
</script>
