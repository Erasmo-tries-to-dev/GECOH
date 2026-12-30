<template>
    <div
        v-if="review"
        class="p-5 bg-amber-50 border border-amber-200 rounded-xl shadow-sm transition-all hover:shadow-md"
    >
        <!-- Header: Title & Actions -->
        <div class="flex justify-between items-start mb-3">
            <h3 class="text-lg font-bold text-gray-800">Tu reseña</h3>

            <div class="flex gap-3">
                <button
                    @click="$emit('edit', review)"
                    class="flex items-center gap-1.5 text-blue-600 hover:text-blue-800 text-sm font-medium transition-colors"
                >
                    <Pencil class="w-4 h-4" />
                    <span>Editar</span>
                </button>

                <button
                    @click="$emit('delete', review.id)"
                    class="flex items-center gap-1.5 text-red-600 hover:text-red-800 text-sm font-medium transition-colors"
                >
                    <Trash2 class="w-4 h-4" />
                    <span>Eliminar</span>
                </button>
            </div>
        </div>

        <!-- Rating Stars -->
        <div class="flex items-center gap-1 mb-3">
            <Star
                v-for="index in 5"
                :key="index"
                class="w-5 h-5 transition-colors"
                :class="getStarClasses(index)"
                :fill="shouldFillStar(index) ? 'currentColor' : 'none'"
            />
        </div>

        <!-- Comment Content -->
        <p
            class="text-gray-700 whitespace-pre-wrap leading-relaxed text-sm mb-4"
        >
            {{ review.comment || "Sin comentario." }}
        </p>

        <!-- Footer: Date -->
        <div class="border-t border-amber-200/50 pt-3">
            <p class="text-gray-500 text-xs font-medium">
                Publicada el {{ formattedDate }}
            </p>
        </div>
    </div>
</template>

<script setup>
import { computed } from "vue";
import { Pencil, Trash2, Star } from "lucide-vue-next";

// --- Props ---
const props = defineProps({
    review: {
        type: Object,
        required: false,
        default: null,
    },
});

// --- Emits ---
defineEmits(["edit", "delete"]);

// --- Computed ---
const formattedDate = computed(() => {
    if (!props.review?.created_at) return "";
    // Estandarizar formato visual (YYYY/MM/DD)
    return props.review.created_at.replaceAll("-", "/");
});

// --- Logic: Stars ---
const shouldFillStar = (index) => {
    return props.review ? index <= props.review.rating : false;
};

const getStarClasses = (index) => {
    return shouldFillStar(index) ? "text-amber-500" : "text-gray-300";
};
</script>
