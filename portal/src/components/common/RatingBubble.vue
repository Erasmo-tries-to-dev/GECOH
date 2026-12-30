<template>
    <div class="flex items-center gap-1">
        <Star class="w-3 h-3 text-amber-300" fill="currentColor" />
        <span class="font-medium leading-none">
            {{ formattedRating }}
        </span>
    </div>
</template>

<script setup>
import { computed } from "vue";
import { Star } from "lucide-vue-next";

// --- Props ---
const props = defineProps({
    rating: {
        type: [Number, String],
        required: true,
    },
});

// --- Computed ---
const formattedRating = computed(() => {
    const val = parseFloat(props.rating);
    // Retorna el número con 1 decimal (ej: 4.5) o un guion si no es válido
    return !isNaN(val) ? val.toFixed(1) : "-";
});
</script>
