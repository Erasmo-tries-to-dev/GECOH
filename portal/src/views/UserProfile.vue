<template>
    <!-- Loading Skeleton -->
    <div
        v-if="isLoading"
        class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 animate-pulse"
    >
        <div class="lg:grid lg:grid-cols-12 lg:gap-8">
            <aside class="lg:col-span-4 xl:col-span-3">
                <div class="bg-gray-200 rounded-lg h-72 w-full"></div>
            </aside>

            <main class="lg:col-span-8 xl:col-span-9 mt-6 lg:mt-0">
                <div class="bg-gray-200 rounded-t-lg h-12 w-1/2"></div>
                <div class="bg-gray-200 rounded-b-lg h-96 w-full mt-2"></div>
            </main>
        </div>
    </div>

    <!-- Main Content -->
    <Transition name="fade">
        <div
            v-if="!isLoading"
            class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8"
        >
            <div class="lg:grid lg:grid-cols-12 lg:gap-8">
                <!-- Sidebar: Profile Info -->
                <aside class="lg:col-span-4 xl:col-span-3">
                    <div class="lg:sticky lg:top-8">
                        <div v-if="profileData">
                            <UserProfileCard :data="profileData" />
                        </div>

                        <!-- Error State for Profile -->
                        <div
                            v-else-if="error"
                            class="p-4 bg-white shadow-sm rounded-lg border border-red-200"
                        >
                            <p
                                class="text-red-700 font-medium flex items-center gap-2"
                            >
                                <span>⚠️</span> No se pudieron cargar los datos
                                del perfil.
                            </p>
                        </div>
                    </div>
                </aside>

                <!-- Main Area: Tabs & Content -->
                <main class="lg:col-span-8 xl:col-span-9 mt-6 lg:mt-0">
                    <!-- Tabs Navigation -->
                    <div class="border-b border-gray-200">
                        <nav class="-mb-px flex space-x-6" aria-label="Tabs">
                            <button
                                v-for="tab in TABS"
                                :key="tab.key"
                                @click="activeTab = tab.key"
                                :class="[
                                    activeTab === tab.key
                                        ? 'border-amber-500 text-amber-600'
                                        : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300',
                                    'group inline-flex items-center py-3 px-1 border-b-2 font-medium text-sm transition-colors',
                                ]"
                            >
                                <component
                                    :is="tab.icon"
                                    :class="[
                                        activeTab === tab.key
                                            ? 'text-amber-500'
                                            : 'text-gray-400 group-hover:text-gray-500',
                                        '-ml-0.5 mr-2 h-5 w-5',
                                    ]"
                                />
                                <span>{{ tab.label }}</span>
                            </button>
                        </nav>
                    </div>

                    <!-- Tab Content -->
                    <div class="mt-6">
                        <KeepAlive>
                            <component :is="currentTabComponent" />
                        </KeepAlive>
                    </div>
                </main>
            </div>
        </div>
    </Transition>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRouter } from "vue-router";
import { Heart, MessageSquareText } from "lucide-vue-next";
import { useApi } from "@/services/useApi";

// Components
import UserProfileCard from "@/components/user/UserProfileCard.vue";
import UserReviewsTabs from "@/components/user/UserReviewsTabs.vue";
import UserFavorites from "@/components/user/UserFavorites.vue";

// --- Constants ---
const TABS = [
    {
        key: "favorites",
        label: "Mis Favoritos",
        icon: Heart,
        component: UserFavorites,
    },
    {
        key: "reviews",
        label: "Mis Reseñas",
        icon: MessageSquareText,
        component: UserReviewsTabs,
    },
];

// --- Composables ---
const router = useRouter();
const { fetchData, isLoading, error } = useApi();

// --- State ---
const profileData = ref(null);
const activeTab = ref("favorites");

// --- Computed ---
const currentTabComponent = computed(() => {
    const tab = TABS.find((t) => t.key === activeTab.value);
    return tab ? tab.component : null;
});

// --- Logic ---

const validateSession = () => {
    const token = localStorage.getItem("jwt_token");
    if (!token) {
        router
            .replace({ path: "/", query: { error: "access_denied" } })
            .catch(() => {});
        return false;
    }
    return true;
};

const loadUserProfile = async () => {
    if (!validateSession()) return;

    try {
        // Solo cargamos profileData.
        // Los componentes hijos (UserFavorites/UserReviews) deben encargarse de su propia data
        // o recibirla por props si fuera necesario (en el legacy no se pasaban props).
        profileData.value = await fetchData("/me/profiledata");
    } catch (e) {
        console.error("Error loading profile:", e);
    }
};

// --- Lifecycle ---
onMounted(() => {
    loadUserProfile();
});
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
    transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
    opacity: 0;
}
</style>
