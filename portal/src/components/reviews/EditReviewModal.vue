<template>
    <Transition
        enter-active-class="transition duration-200 ease-out"
        enter-from-class="opacity-0"
        enter-to-class="opacity-100"
        leave-active-class="transition duration-150 ease-in"
        leave-from-class="opacity-100"
        leave-to-class="opacity-0"
    >
        <div
            v-if="show"
            class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-gray-900/50 backdrop-blur-sm"
            role="dialog"
            aria-modal="true"
        >
            <!-- Overlay Click Handler -->
            <div class="absolute inset-0" @click="$emit('cancel')"></div>

            <!-- Modal Content -->
            <div
                class="relative bg-white rounded-2xl shadow-2xl p-6 w-full max-w-lg border border-gray-100 transform transition-all"
            >
                <h2 class="text-2xl font-bold text-gray-800 mb-2 text-center">
                    Editar reseña
                </h2>

                <!-- Dynamic Emoji -->
                <div class="text-4xl mb-6 text-center animate-bounce-short">
                    {{ currentEmoji }}
                </div>

                <!-- Star Rating -->
                <div class="mb-6">
                    <label
                        class="block mb-2 font-medium text-gray-700 text-center"
                    >
                        Puntuación
                    </label>
                    <div class="flex items-center justify-center space-x-2">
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
                                :fill="
                                    shouldFillStar(starIndex)
                                        ? 'currentColor'
                                        : 'none'
                                "
                            />
                        </button>
                    </div>
                </div>

                <!-- Comment Section -->
                <div class="mb-2">
                    <label class="block mb-2 font-medium text-gray-700">
                        Comentario
                    </label>
                    <textarea
                        v-model="formData.comment"
                        @input="handleInput"
                        rows="4"
                        class="w-full border border-gray-300 rounded-lg px-3 py-2 focus:ring-2 focus:ring-amber-400 focus:border-amber-400 resize-none transition-shadow"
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
                <div class="flex justify-end space-x-3 mt-8">
                    <button
                        @click="$emit('cancel')"
                        class="px-4 py-2 bg-white border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 font-medium transition-colors"
                    >
                        Cancelar
                    </button>

                    <button
                        @click="handleSave"
                        :disabled="!!validationError"
                        class="px-4 py-2 bg-amber-600 text-white rounded-lg hover:bg-amber-700 disabled:opacity-50 disabled:cursor-not-allowed font-medium shadow-sm transition-all"
                    >
                        Guardar cambios
                    </button>
                </div>
            </div>
        </div>
    </Transition>
</template>

<script setup>
import { ref, watch, computed } from "vue";
import { Star } from "lucide-vue-next";

// --- Constants ---
const MIN_LENGTH = 20;
const MAX_LENGTH = 1000;
const EMOJIS = ["😡", "😕", "😐", "🙂", "😄"];

// --- Props & Emits ---
const props = defineProps({
    show: {
        type: Boolean,
        required: true,
    },
    review: {
        type: Object,
        default: () => ({ rating: 5, comment: "" }),
    },
});

const emit = defineEmits(["save", "cancel"]);

// --- State ---
const formData = ref({ ...props.review });
const isTouched = ref(false);
const hoveredRating = ref(0);

// --- Computed: UI Helpers ---
const currentLength = computed(
    () => formData.value.comment?.trim().length || 0,
);
const isOverLimit = computed(() => currentLength.value > MAX_LENGTH);

const currentEmoji = computed(() => {
    const index = formData.value.rating - 1;
    return EMOJIS[index] || "😐";
});

// --- Computed: Validation & Feedback ---

const feedbackMessage = computed(() => {
    if (!isTouched.value) return "Podés contarnos lo que quieras 😊";

    if (currentLength.value === 0) return "¿Qué te gustaría compartir?";
    if (currentLength.value < MIN_LENGTH)
        return "Va tomando forma, podés ampliar un poquito ✨";
    if (currentLength.value > MAX_LENGTH)
        return "Te inspiraste bastante 😅, capaz conviene resumir.";

    return "¡Perfecto! Tu comentario está listo 🙌";
});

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

const handleInput = () => {
    if (!isTouched.value) {
        isTouched.value = true;
    }
};

const handleSave = () => {
    isTouched.value = true;
    if (validationError.value) return;

    emit("save", { ...formData.value });
};

// --- Watchers ---

// Sincronizar datos cuando cambia la prop review (ej: al abrir el modal con una review diferente)
watch(
    () => props.review,
    (newVal) => {
        formData.value = { ...newVal };
        isTouched.value = false;
        hoveredRating.value = 0;
    },
    { deep: true },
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
