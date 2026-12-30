<template>
    <div
        v-if="open"
        class="bg-amber-50 border border-amber-200 rounded-xl p-6 shadow-inner relative transition-all duration-300"
    >
        <h3 class="text-lg font-semibold mb-2 text-center text-gray-800">
            Escribir reseña
        </h3>

        <!-- Dynamic Emoji Feedback -->
        <div class="text-4xl mb-4 text-center animate-bounce-short">
            {{ currentEmoji }}
        </div>

        <!-- Star Rating System -->
        <div class="flex space-x-2 mb-6 justify-center">
            <button
                v-for="starIndex in 5"
                :key="starIndex"
                type="button"
                @mouseenter="handleRatingHover(starIndex)"
                @mouseleave="handleRatingLeave"
                @click="handleRatingSelect(starIndex)"
                class="transition-transform transform hover:scale-110 focus:outline-none"
            >
                <Star
                    class="w-8 h-8 transition-colors duration-200"
                    :class="getStarClasses(starIndex)"
                    :fill="shouldFillStar(starIndex) ? 'currentColor' : 'none'"
                />
            </button>
        </div>

        <!-- Comment Section -->
        <div class="mb-2">
            <textarea
                v-model="formData.comment"
                @input="handleCommentInput"
                class="w-full p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-amber-400 focus:border-amber-400 bg-white transition-shadow"
                rows="4"
                placeholder="Contanos tu experiencia…"
            ></textarea>

            <!-- Feedback & Counter -->
            <div class="flex justify-between mt-2 text-sm items-center">
                <span
                    class="text-gray-600 italic transition-opacity duration-300"
                >
                    {{ feedbackMessage }}
                </span>

                <span
                    :class="[
                        'font-medium transition-colors',
                        isOverLimit ? 'text-red-600' : 'text-gray-500',
                    ]"
                >
                    {{ currentLength }} / {{ MAX_LENGTH }}
                </span>
            </div>
        </div>

        <!-- Actions -->
        <div class="mt-6 flex justify-end space-x-3">
            <button
                @click="handleCancel"
                class="px-4 py-2 bg-white border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 font-medium transition-colors"
            >
                Cancelar
            </button>

            <button
                @click="handleSubmit"
                :disabled="loading || !!validationError"
                class="px-4 py-2 bg-amber-600 text-white rounded-lg hover:bg-amber-700 disabled:opacity-50 disabled:cursor-not-allowed font-medium shadow-sm transition-all"
            >
                {{ loading ? "Enviando..." : "Enviar" }}
            </button>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, watch } from "vue";
import { Star } from "lucide-vue-next";

// --- Constants ---
const MIN_LENGTH = 20;
const MAX_LENGTH = 1000;
const EMOJIS = ["😡", "😕", "😐", "🙂", "😄"];

// --- Props & Emits ---
const props = defineProps({
    open: {
        type: Boolean,
        default: false,
    },
    loading: {
        type: Boolean,
        default: false,
    },
    initialReview: {
        type: Object,
        default: () => ({ rating: 5, comment: "" }),
    },
});

const emit = defineEmits(["submit", "cancel"]);

// --- State ---
const formData = ref({ rating: 5, comment: "" });
const isTouched = ref(false);
const hoveredRating = ref(0);

// --- Computed: UI Helpers ---
const currentLength = computed(() => formData.value.comment.trim().length);
const isOverLimit = computed(() => currentLength.value > MAX_LENGTH);

const currentEmoji = computed(() => {
    const index = formData.value.rating - 1;
    return EMOJIS[index] || "😐";
});

// --- Computed: Validation & Feedback ---

/**
 * Genera un mensaje amigable para guiar al usuario mientras escribe.
 * No bloquea el envío, solo mejora la UX.
 */
const feedbackMessage = computed(() => {
    if (!isTouched.value) return "Contanos tu experiencia 😊";

    if (currentLength.value === 0) return "¿Qué te gustaría compartir?";
    if (currentLength.value < MIN_LENGTH)
        return "Va tomando forma, contanos un poco más ✨";
    if (currentLength.value > MAX_LENGTH)
        return "Te inspiraste bastante 😅, resumí un poquito.";

    return "¡Perfecto! Tu comentario está listo 🙌";
});

/**
 * Validación estricta para bloquear el botón de envío.
 */
const validationError = computed(() => {
    if (!isTouched.value) return null;

    if (currentLength.value === 0) return "El comentario es requerido.";
    if (currentLength.value < MIN_LENGTH)
        return `Mínimo ${MIN_LENGTH} caracteres.`;
    if (currentLength.value > MAX_LENGTH)
        return `Máximo ${MAX_LENGTH} caracteres.`;

    return null;
});

// --- Logic: Star Rating ---

const handleRatingHover = (index) => {
    hoveredRating.value = index;
};

const handleRatingLeave = () => {
    hoveredRating.value = 0;
};

const handleRatingSelect = (index) => {
    formData.value.rating = index;
};

const shouldFillStar = (index) => {
    if (hoveredRating.value > 0) {
        return index <= hoveredRating.value;
    }
    return index <= formData.value.rating;
};

const getStarClasses = (index) => {
    const isActive = shouldFillStar(index);
    return isActive ? "text-amber-500" : "text-gray-300";
};

// --- Logic: Form Handling ---

const handleCommentInput = () => {
    if (!isTouched.value) {
        isTouched.value = true;
    }
};

const handleCancel = () => {
    emit("cancel");
};

const handleSubmit = () => {
    // Forzar estado 'touched' para mostrar errores si el usuario intenta enviar vacío
    isTouched.value = true;

    if (validationError.value) return;

    emit("submit", { ...formData.value });
};

// --- Watchers ---

// Sincroniza el estado local cuando cambian las props (ej: al reabrir el formulario)
watch(
    () => props.initialReview,
    (newValue) => {
        formData.value = { ...newValue };
        isTouched.value = false;
        hoveredRating.value = 0;
    },
    { immediate: true, deep: true },
);
</script>

<style scoped>
@keyframes bounce-short {
    0%,
    100% {
        transform: translateY(0);
    }
    50% {
        transform: translateY(-5px);
    }
}

.animate-bounce-short {
    animation: bounce-short 0.5s ease-in-out;
}
</style>
