<template>
    <div class="flex items-start space-x-4">
        <!-- Site Thumbnail/Card -->
        <div class="flex-shrink-0">
            <SiteCard :site="review.site" />
        </div>

        <!-- Review Content -->
        <div class="flex-1 min-w-0">
            <div class="space-y-2">
                <!-- Rating -->
                <div>
                    <StarRating :rating="review.rating" />
                </div>

                <!-- Comment -->
                <p class="text-base text-gray-700 italic leading-relaxed">
                    "{{ review.comment }}"
                </p>

                <!-- Date -->
                <p class="text-sm text-gray-500">
                    {{ formattedDate }}
                </p>
            </div>
        </div>
    </div>
</template>

<script setup>
import { computed } from "vue";
import SiteCard from "@/components/sites/SiteCard.vue";
import StarRating from "@/components/StarRating.vue";

// --- Props ---
const props = defineProps({
    review: {
        type: Object,
        required: true,
    },
});

// --- Computed ---
const formattedDate = computed(() => {
    if (!props.review.created_at) return "";
    // Formato visual: YYYY/MM/DD
    return props.review.created_at.replaceAll("-", "/");
});
</script>
