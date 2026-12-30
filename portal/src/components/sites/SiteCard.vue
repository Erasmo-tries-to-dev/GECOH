<template>
    <router-link
        :to="siteDetailRoute"
        class="group bg-white shadow-xl rounded-xl overflow-hidden flex flex-col transition-all duration-300 hover:shadow-2xl hover:scale-[1.02] h-full"
    >
        <!-- Cover Image Section -->
        <div
            class="h-36 bg-gray-200 flex items-center justify-center relative overflow-hidden"
        >
            <img
                v-if="coverImageUrl"
                :src="coverImageUrl"
                :alt="site.name"
                class="w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
            />

            <!-- Fallback Placeholder -->
            <div
                v-else
                class="w-full h-full bg-amber-700 flex items-center justify-center"
            >
                <ImageIcon class="w-12 h-12 text-white/50" />
            </div>

            <!-- Rating Badge -->
            <div
                class="absolute top-2 right-2 bg-black/60 backdrop-blur-sm text-amber-300 px-2 py-0.5 rounded-full text-sm font-semibold flex items-center gap-1 shadow-sm"
            >
                <RatingBubble :rating="site.rating" />
            </div>
        </div>

        <!-- Content Section -->
        <div class="p-4 flex flex-col space-y-2 flex-1">
            <!-- Title -->
            <h3
                class="text-lg font-bold text-gray-800 truncate"
                :title="site.name"
            >
                {{ site.name }}
            </h3>

            <!-- Location -->
            <div
                class="text-sm text-gray-600 flex items-center gap-1.5"
                :title="`${site.city}, ${site.state}`"
            >
                <MapPin class="w-4 h-4 flex-shrink-0 text-gray-500" />
                <span class="truncate">{{ site.city }}, {{ site.state }}</span>
            </div>

            <!-- Condition -->
            <div
                class="text-sm text-gray-600 flex items-center gap-1.5"
                :title="`Estado: ${site.condition}`"
            >
                <ShieldCheck class="w-4 h-4 flex-shrink-0 text-gray-500" />
                <span class="truncate">{{ site.condition }}</span>
            </div>

            <!-- Tags -->
            <div
                v-if="visibleTags.length > 0"
                class="pt-2 flex flex-wrap gap-1.5 mt-auto"
            >
                <span
                    v-for="tag in visibleTags"
                    :key="tag.id"
                    class="bg-gray-100 text-gray-700 px-2 py-0.5 rounded-full text-xs font-medium border border-gray-200"
                >
                    {{ tag.name }}
                </span>
                <span
                    v-if="remainingTagsCount > 0"
                    class="bg-gray-200 text-gray-800 px-1.5 py-0.5 rounded-full text-xs font-medium"
                >
                    +{{ remainingTagsCount }}
                </span>
            </div>
        </div>
    </router-link>
</template>

<script setup>
import { computed } from "vue";
import { useRoute } from "vue-router";
import { MapPin, ShieldCheck, ImageIcon } from "lucide-vue-next";
import RatingBubble from "@/components/common/RatingBubble.vue";

// --- Props ---
const props = defineProps({
    site: {
        type: Object,
        required: true,
    },
    useTestImages: {
        type: Boolean,
        default: false,
    },
});

// --- Composables ---
const route = useRoute();

// --- Computed: Image Logic ---
const coverImageUrl = computed(() => {
    // 1. Prioridad: Imagen real del backend
    if (props.site.portada?.url) {
        return props.site.portada.url;
    }

    // 2. Fallback: Imagen de prueba (si está habilitado)
    if (props.useTestImages) {
        return `https://picsum.photos/seed/${props.site.id}/512/288`;
    }

    // 3. Default: Null (renderiza el icono de placeholder)
    return null;
});

// --- Computed: Tags Logic ---
const TAGS_LIMIT = 5;

const visibleTags = computed(() => {
    if (!props.site.tags || !Array.isArray(props.site.tags)) return [];
    return props.site.tags.slice(0, TAGS_LIMIT);
});

const remainingTagsCount = computed(() => {
    if (!props.site.tags) return 0;
    return Math.max(0, props.site.tags.length - TAGS_LIMIT);
});

// --- Computed: Navigation ---
const siteDetailRoute = computed(() => {
    return {
        name: "SiteDetail",
        params: { id: props.site.id },
        query: {
            from: route.fullPath, // Para poder volver a la búsqueda/filtro actual
        },
    };
});
</script>
