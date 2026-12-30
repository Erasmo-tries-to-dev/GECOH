<template>
    <div class="mt-8">
        <h2 class="text-2xl font-bold text-gray-800 mb-4">
            Reseñas de Usuarios
        </h2>

        <div v-if="hasReviews">
            <!-- Review Counter -->
            <p class="text-sm text-gray-600 mb-4 font-medium">
                {{ reviewCountLabel }}
            </p>

            <!-- Reviews List -->
            <div class="space-y-6">
                <article
                    v-for="review in reviews"
                    :key="review.id"
                    class="border-b border-gray-100 pb-6 last:border-0"
                >
                    <!-- Header: Rating & Date -->
                    <div class="flex justify-between items-start mb-2">
                        <StarRating :rating="review.rating" />
                        <span class="text-xs text-gray-400 font-medium">
                            {{ formatDate(review.created_at) }}
                        </span>
                    </div>

                    <!-- Comment Body -->
                    <p
                        class="text-gray-700 mb-3 whitespace-pre-wrap leading-relaxed text-sm"
                    >
                        {{ review.comment }}
                    </p>

                    <!-- Author Info -->
                    <div class="flex items-center gap-2">
                        <!-- Simple Avatar Placeholder with Initials -->
                        <div
                            class="w-6 h-6 rounded-full bg-amber-100 text-amber-700 flex items-center justify-center text-xs font-bold"
                        >
                            {{ getUserInitials(review.user) }}
                        </div>
                        <p class="text-sm font-semibold text-gray-900">
                            {{ formatUserName(review.user) }}
                        </p>
                    </div>

                    <!-- Actions Slot (Delete/Edit buttons) -->
                    <div v-if="$slots.actions" class="mt-3">
                        <slot name="actions" :review="review"></slot>
                    </div>
                </article>
            </div>
        </div>

        <!-- Empty State -->
        <div
            v-else
            class="flex flex-col items-center justify-center p-8 border border-dashed border-gray-200 rounded-xl bg-gray-50/50 text-center"
        >
            <p class="text-gray-500 italic">
                Aún no hay reseñas para este sitio.
            </p>
        </div>
    </div>
</template>

<script setup>
import { computed } from "vue";
import StarRating from "@/components/common/StarRating.vue";

// --- Props ---
const props = defineProps({
    reviews: {
        type: Array,
        default: () => [],
    },
    totalReviews: {
        type: Number,
        default: 0,
    },
});

// --- Computed ---
const hasReviews = computed(() => props.reviews && props.reviews.length > 0);

const reviewCountLabel = computed(() => {
    const count = props.reviews.length;
    const total = props.totalReviews;

    if (count === total) {
        return `Mostrando ${count} reseñas.`;
    }
    return `Mostrando ${count} reseñas de ${total}.`;
});

// --- Helpers ---

const formatDate = (dateString) => {
    if (!dateString) return "";
    // Convierte YYYY-MM-DD a YYYY/MM/DD para consistencia visual
    return dateString.replaceAll("-", "/");
};

const formatUserName = (user) => {
    if (!user) return "Usuario Anónimo";
    return `${user.name} ${user.surname}`;
};

const getUserInitials = (user) => {
    if (!user || !user.name) return "?";
    return user.name.charAt(0).toUpperCase();
};
</script>
