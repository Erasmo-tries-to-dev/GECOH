<template>
    <div class="bg-white shadow-lg rounded-lg p-6 flex flex-col items-center">
        <!-- Avatar Section -->
        <div class="flex-shrink-0 mb-4">
            <img
                :src="data.picture"
                :alt="fullName"
                class="w-32 h-32 object-cover rounded-full border-4 border-gray-100"
            />
        </div>

        <!-- User Info Section -->
        <div class="text-center">
            <h3 class="text-2xl font-semibold text-gray-900">
                {{ fullName }}
            </h3>

            <p class="text-base text-gray-500 mt-1">
                {{ data.email }}
            </p>

            <p class="text-sm italic text-gray-400 mt-3">
                Se unió en: {{ formattedJoinDate }}
            </p>
        </div>
    </div>
</template>

<script setup>
import { computed } from "vue";

// --- Props ---
const props = defineProps({
    data: {
        type: Object,
        required: true,
    },
});

// --- Computed ---
const fullName = computed(() => {
    return `${props.data.name} ${props.data.surname}`;
});

const formattedJoinDate = computed(() => {
    if (!props.data.created_at) return "";
    // Separa la fecha de la hora y retorna solo la primera parte (YYYY-MM-DD)
    return props.data.created_at.split(" ")[0];
});
</script>
