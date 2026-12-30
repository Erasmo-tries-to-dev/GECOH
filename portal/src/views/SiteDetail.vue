<template>
    <div class="min-h-screen bg-gray-100">
        <div class="container mx-auto p-6">
            <!-- Notification Toast -->
            <transition name="fade">
                <div
                    v-if="notification.show"
                    :class="[
                        'fixed top-6 right-6 px-4 py-3 rounded-lg shadow-lg text-white font-medium flex items-center space-x-2 z-50',
                        notification.type === 'success'
                            ? 'bg-green-600'
                            : notification.type === 'error'
                              ? 'bg-red-600'
                              : 'bg-amber-500',
                    ]"
                >
                    <span v-if="notification.type === 'success'">✅</span>
                    <span v-else-if="notification.type === 'error'">❌</span>
                    <span v-else>⚠️</span>
                    <span>{{ notification.message }}</span>
                </div>
            </transition>

            <!-- Loading State -->
            <div
                v-if="isLoadingSite"
                class="text-center text-lg text-amber-600"
            >
                Cargando detalles del sitio...
            </div>

            <!-- Error State -->
            <div v-else-if="errorSite" class="text-center text-lg text-red-500">
                {{ errorSite.message || "Error al cargar el sitio." }}
            </div>

            <!-- Content -->
            <div
                v-else-if="siteData"
                class="bg-white p-6 rounded-2xl shadow-xl border border-gray-200 max-w-2xl mx-auto"
            >
                <!-- Header & Navigation -->
                <button
                    @click="handleGoBack"
                    class="flex items-center mb-2 text-amber-600 hover:text-amber-800 font-medium transition-colors"
                >
                    <ChevronLeft class="w-5 h-5 mr-1" />
                    <span>Volver</span>
                </button>

                <div class="flex justify-between items-start mb-2 gap-4">
                    <h1
                        class="text-2xl md:text-3xl font-extrabold text-gray-900 flex-1 min-w-0 break-words"
                    >
                        {{ siteData.name }}
                    </h1>

                    <div class="flex items-center flex-shrink-0">
                        <div
                            v-if="siteData.rating"
                            class="bg-black/50 backdrop-blur-sm text-amber-300 px-2 py-0.5 rounded-full text-sm font-semibold flex items-center gap-1 mr-3"
                        >
                            <RatingBubble :rating="siteData.rating" />
                        </div>

                        <button
                            @click="toggleFavorite"
                            :disabled="isLoadingFavorite"
                            class="text-4xl md:text-5xl transition-all cursor-pointer focus:outline-none leading-none"
                            title="Agregar a favoritos"
                        >
                            <span
                                :class="{
                                    'text-amber-500 scale-110': isFavorite,
                                    'text-gray-300 hover:text-amber-400':
                                        !isFavorite,
                                    'opacity-50': isLoadingFavorite,
                                }"
                                >★</span
                            >
                        </button>
                    </div>
                </div>

                <!-- Metadata -->
                <div
                    class="flex flex-wrap items-center text-sm text-gray-600 mb-6 gap-x-4 gap-y-2"
                >
                    <div class="flex items-center">
                        <MapPin class="h-4 w-4 mr-1 text-amber-500" />
                        <span class="font-medium">
                            {{ siteData.city }}, {{ siteData.state }}
                        </span>
                    </div>

                    <div v-if="siteData.opening_year" class="flex items-center">
                        <Calendar class="h-4 w-4 mr-1 text-amber-500" />
                        <span>Desde {{ siteData.opening_year }}</span>
                    </div>

                    <div class="flex items-center">
                        <Wrench class="h-4 w-4 mr-1 text-amber-500" />
                        <span
                            >Condición:
                            <strong>{{ siteData.condition }}</strong></span
                        >
                    </div>
                </div>

                <!-- Image Carousel -->
                <div class="relative w-full aspect-video mb-6 group">
                    <img
                        v-if="siteImages.length > 0"
                        :src="siteImages[activeImageIndex].url"
                        :alt="siteImages[activeImageIndex].alt || siteData.name"
                        class="w-full h-full rounded-xl object-cover shadow-lg bg-gray-200 transition-opacity duration-300"
                        :key="siteImages[activeImageIndex].url"
                        style="animation: fadeIn 0.3s forwards"
                    />
                    <div
                        v-else
                        class="w-full h-full bg-amber-600/40 flex items-center justify-center rounded-xl"
                    >
                        <ImageIcon class="w-12 h-12 text-white/50" />
                    </div>

                    <!-- Carousel Controls -->
                    <template v-if="siteImages.length > 1">
                        <button
                            @click.prevent="handlePrevImage"
                            class="absolute left-2 top-1/2 -translate-y-1/2 bg-black/40 text-white p-2 rounded-full hover:bg-black/60 transition opacity-0 group-hover:opacity-100 focus:opacity-100"
                            aria-label="Imagen anterior"
                        >
                            <ChevronLeft class="w-6 h-6" />
                        </button>

                        <button
                            @click.prevent="handleNextImage"
                            class="absolute right-2 top-1/2 -translate-y-1/2 bg-black/40 text-white p-2 rounded-full hover:bg-black/60 transition opacity-0 group-hover:opacity-100 focus:opacity-100"
                            aria-label="Siguiente imagen"
                        >
                            <ChevronRight class="w-6 h-6" />
                        </button>

                        <div
                            class="absolute bottom-3 left-1/2 -translate-x-1/2 flex space-x-2"
                        >
                            <button
                                v-for="(_, index) in siteImages"
                                :key="`dot-${index}`"
                                @click="activeImageIndex = index"
                                :class="[
                                    'w-2.5 h-2.5 rounded-full transition-all duration-300',
                                    activeImageIndex === index
                                        ? 'bg-white scale-110'
                                        : 'bg-white/50 hover:bg-white/75',
                                ]"
                                :aria-label="`Ir a imagen ${index + 1}`"
                            ></button>
                        </div>
                    </template>
                </div>

                <!-- Tags & Description -->
                <div v-if="siteData.tags?.length" class="mb-6">
                    <h2 class="text-xl font-semibold text-gray-800 mb-2">
                        Etiquetas
                    </h2>
                    <div class="flex flex-wrap gap-2">
                        <router-link
                            v-for="tag in siteData.tags"
                            :key="tag.id"
                            :to="{ path: '/filter', query: { tags: tag.id } }"
                            class="px-3 py-1 bg-amber-100 text-amber-800 rounded-full text-sm font-medium transition-colors hover:bg-amber-200 cursor-pointer"
                        >
                            #{{ tag.name }}
                        </router-link>
                    </div>
                </div>

                <div class="mb-6 mt-6">
                    <h2 class="text-xl font-semibold text-gray-800 mb-2">
                        Descripción
                    </h2>
                    <p class="text-gray-600 whitespace-pre-wrap">
                        {{ displayDescription }}
                    </p>
                    <button
                        v-if="hasLongDescription"
                        @click="toggleDescription"
                        class="text-amber-600 hover:text-amber-700 mt-2 text-sm font-medium"
                    >
                        {{ showFullDescription ? "Ver menos" : "Ver más" }}
                    </button>
                </div>

                <!-- Map -->
                <div class="mb-6">
                    <div class="grid grid-cols-1 md:grid-cols-1 gap-4">
                        <SiteMap :sites="[siteData]" />
                    </div>
                </div>

                <!-- Reviews Section -->
                <div class="flex flex-col space-y-4 mb-6">
                    <!-- Disabled Message -->
                    <div
                        v-if="!areReviewsEnabled"
                        class="text-center text-amber-700 bg-amber-100 p-4 rounded-lg border border-amber-300 shadow font-medium"
                    >
                        ✋
                        {{
                            reviewsDisabledMessage ||
                            "Las reseñas están deshabilitadas temporalmente."
                        }}
                    </div>

                    <!-- Write Review Button -->
                    <button
                        v-if="areReviewsEnabled && !hasUserReview"
                        @click="handleOpenReviewModal"
                        class="px-4 py-2 bg-amber-600 text-white rounded-lg hover:bg-amber-700 shadow-md flex items-center space-x-2 w-fit self-end transition-colors"
                    >
                        <span>✍️</span>
                        <span>{{
                            isReviewModalOpen
                                ? "Cerrar reseña"
                                : "Escribir reseña"
                        }}</span>
                    </button>

                    <CreateReviewModal
                        :open="
                            isReviewModalOpen &&
                            areReviewsEnabled &&
                            !hasUserReview
                        "
                        :loading="isSubmittingReview"
                        :initialReview="newReviewData"
                        @cancel="handleCloseReviewModal"
                        @submit="handleSubmitReview"
                    />
                </div>

                <!-- User's Own Review -->
                <div v-if="userOwnReview" class="mb-8">
                    <UserOwnReview
                        :review="userOwnReview"
                        @edit="handleOpenEditModal"
                        @delete="handleOpenDeleteModal"
                    />
                </div>

                <hr class="my-8" />

                <!-- Other Reviews List -->
                <div v-if="isLoadingReviews" class="text-center text-gray-500">
                    Cargando reseñas...
                </div>

                <div v-else-if="errorReviews" class="text-center text-red-500">
                    {{ errorReviews.message }}
                </div>

                <div v-else>
                    <ReviewList
                        :reviews="otherUserReviews"
                        :totalReviews="totalReviews"
                    />

                    <!-- Pagination -->
                    <footer
                        v-if="totalPages > 1"
                        class="flex items-center justify-between mt-8 pt-4 border-t border-gray-200"
                    >
                        <button
                            @click="changePage(currentPage - 1)"
                            :disabled="currentPage === 1"
                            class="inline-flex items-center gap-2 px-3 py-1.5 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            <ChevronLeft class="w-5 h-5" />
                            <span class="hidden md:block">Anterior</span>
                        </button>

                        <span class="text-sm text-gray-600">
                            Página {{ currentPage }} de {{ totalPages }}
                        </span>

                        <button
                            @click="changePage(currentPage + 1)"
                            :disabled="currentPage === totalPages"
                            class="inline-flex items-center gap-2 px-3 py-1.5 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            <span class="hidden md:block">Siguiente</span>
                            <ChevronRight class="w-5 h-5" />
                        </button>
                    </footer>
                </div>
            </div>

            <!-- Not Found -->
            <div
                v-else-if="isInitialized"
                class="text-center text-lg text-gray-500"
            >
                Sitio no encontrado.
            </div>
        </div>
    </div>

    <!-- Modals -->
    <ConfirmModal
        :show="isDeleteModalOpen"
        title="Eliminar reseña"
        message="¿Seguro que deseas eliminar tu reseña? Esta acción no se puede deshacer."
        confirmText="Eliminar"
        cancelText="Cancelar"
        @confirm="handleDeleteReview"
        @cancel="handleCloseDeleteModal"
    />

    <EditReviewModal
        :show="isEditModalOpen"
        :review="reviewToEdit"
        @save="handleSaveEditedReview"
        @cancel="handleCloseEditModal"
    />

    <ContinueWithGoogle
        v-if="isGoogleAuthModalOpen"
        :redirectUrl="currentUrl"
        :show="isGoogleAuthModalOpen"
        @authenticated="isGoogleAuthModalOpen = false"
        @cancel="isGoogleAuthModalOpen = false"
    />
</template>

<script setup>
import { ref, onMounted, computed, watch, nextTick } from "vue";
import { useRouter } from "vue-router";
import {
    MapPin,
    Wrench,
    ChevronLeft,
    ChevronRight,
    Calendar,
    ImageIcon,
} from "lucide-vue-next";
import { useApi } from "../services/useApi";

// Components
import SiteMap from "@/components/sites/SiteMap.vue";
import ReviewList from "@/components/reviews/ReviewList.vue";
import CreateReviewModal from "@/components/reviews/CreateReviewModal.vue";
import EditReviewModal from "@/components/reviews/EditReviewModal.vue";
import UserOwnReview from "@/components/reviews/UserOwnReview.vue";
import RatingBubble from "@/components/common/RatingBubble.vue";
import ConfirmModal from "@/components/common/ConfirmModal.vue";
import ContinueWithGoogle from "@/components/auth/ContinueWithGoogle.vue";

// --- Props & Router ---
const props = defineProps({
    id: {
        type: [String, Number],
        required: true,
    },
});

const router = useRouter();
const { fetchData, isLoading: isLoadingSite, error: errorSite } = useApi();
const {
    fetchData: fetchReviewsApi,
    isLoading: isLoadingReviews,
    error: errorReviews,
} = useApi();

// --- State: Notifications ---
const notification = ref({ show: false, message: "", type: "success" });

const showNotification = (msg, type = "success") => {
    notification.value = { show: true, message: msg, type };
    setTimeout(() => (notification.value.show = false), 3500);
};

// --- State: Site Data ---
const siteData = ref(null);
const showFullDescription = ref(false);

const siteImages = computed(() => siteData.value?.images || []);
const hasLongDescription = computed(
    () => siteData.value?.des_long?.length > siteData.value?.des_short?.length,
);
const displayDescription = computed(() =>
    showFullDescription.value
        ? siteData.value?.des_long
        : siteData.value?.des_short,
);

const fetchSiteDetails = async () => {
    try {
        siteData.value = await fetchData(`/sites/${props.id}`);
    } catch (err) {
        if (err.status === 404) {
            router.replace({ name: "NotFound" });
            return;
        }
    } finally {
        isInitialized.value = true;
    }
};

const toggleDescription = () => {
    showFullDescription.value = !showFullDescription.value;
};

const handleGoBack = () => {
    if (window.history.length > 2) {
        router.back();
    } else {
        router.push("/");
    }
};

// --- State: Image Carousel ---
const activeImageIndex = ref(0);

const handleNextImage = () => {
    if (siteImages.value.length === 0) return;
    activeImageIndex.value =
        (activeImageIndex.value + 1) % siteImages.value.length;
};

const handlePrevImage = () => {
    if (siteImages.value.length === 0) return;
    activeImageIndex.value =
        (activeImageIndex.value - 1 + siteImages.value.length) %
        siteImages.value.length;
};

// --- State: Favorites ---
const isFavorite = ref(false);
const isLoadingFavorite = ref(false);
const isInitialized = ref(false);

const checkFavoriteStatus = async () => {
    const token = localStorage.getItem("jwt_token");
    if (!token) {
        isFavorite.value = false;
        return;
    }
    try {
        const data = await fetchData(`/sites/${props.id}/is_favorite`);
        isFavorite.value = data.is_favorite;
    } catch {
        isFavorite.value = false;
    }
};

const toggleFavorite = async () => {
    const token = localStorage.getItem("jwt_token");
    if (!token) {
        triggerAuthRequirement("favorite");
        return;
    }

    isLoadingFavorite.value = true;
    try {
        if (isFavorite.value) {
            await fetchData(`/sites/${props.id}/favorite`, {
                method: "DELETE",
            });
            isFavorite.value = false;
            showNotification("Sitio eliminado de favoritos.", "warning");
        } else {
            await fetchData(`/sites/${props.id}/favorite`, { method: "PUT" });
            isFavorite.value = true;
            showNotification("Sitio agregado a favoritos.", "success");
        }
    } catch (err) {
        if (err.status === 401) {
            triggerAuthRequirement("favorite");
        } else {
            showNotification("No se pudo actualizar el favorito.", "error");
        }
    } finally {
        isLoadingFavorite.value = false;
    }
};

// --- State: Reviews ---
const reviewsPerPage = 25;
const currentPage = ref(1);
const totalPages = ref(1);
const totalReviews = ref(0);
const otherUserReviews = ref([]);
const userOwnReview = ref(null);
const hasUserReview = computed(() => !!userOwnReview.value);

// Flags & Modals
const areReviewsEnabled = ref(false);
const reviewsDisabledMessage = ref("");
const isReviewModalOpen = ref(false);
const isSubmittingReview = ref(false);
const newReviewData = ref({ rating: 5, comment: "" });

// Edit/Delete Modals
const isEditModalOpen = ref(false);
const reviewToEdit = ref(null);
const isDeleteModalOpen = ref(false);
const reviewToDeleteId = ref(null);

const fetchReviewFlags = async () => {
    try {
        const flag = await fetchData("/flags/reviews-enabled");
        areReviewsEnabled.value = flag.enabled;
        reviewsDisabledMessage.value = flag.message || "";
    } catch {
        areReviewsEnabled.value = false;
        reviewsDisabledMessage.value = "Las reseñas están deshabilitadas.";
    }
};

const fetchReviews = async (page = 1) => {
    try {
        // Intentar obtener reseña del usuario actual
        try {
            const userReview = await fetchReviewsApi(
                `/sites/${props.id}/user-review`,
            );
            userOwnReview.value = userReview || null;
        } catch {
            userOwnReview.value = null;
        }

        // Obtener lista paginada
        const data = await fetchReviewsApi(
            `/sites/${props.id}/reviews?page=${page}&per_page=${reviewsPerPage}`,
        );

        const items = data.data || [];
        const meta = data.meta || {};

        // Filtrar la reseña del usuario de la lista general para no duplicarla
        const currentUserEmail = userOwnReview.value?.user?.email;
        otherUserReviews.value = currentUserEmail
            ? items.filter((r) => r.user?.email !== currentUserEmail)
            : items;

        const rawTotal = meta.total || 0;
        // Ajustar total si la reseña del usuario está en el conteo global
        totalReviews.value = currentUserEmail
            ? Math.max(0, rawTotal - 1)
            : rawTotal;
        totalPages.value = Math.ceil(totalReviews.value / reviewsPerPage);
        currentPage.value = meta.page || 1;
    } catch (err) {
        // Error handled by useApi state
    }
};

const changePage = (page) => {
    fetchReviews(page);
};

// Create Review
const handleOpenReviewModal = () => {
    const token = localStorage.getItem("jwt_token");
    if (!token) {
        triggerAuthRequirement("review");
        return;
    }
    isReviewModalOpen.value = !isReviewModalOpen.value;
};

const handleCloseReviewModal = () => {
    isReviewModalOpen.value = false;
    newReviewData.value = { rating: 5, comment: "" };
};

const handleSubmitReview = async (reviewData) => {
    if (reviewData) newReviewData.value = { ...reviewData };

    if (!newReviewData.value.rating) {
        showNotification("Debes seleccionar una puntuación.", "warning");
        return;
    }

    isSubmittingReview.value = true;
    try {
        await fetchData(`/sites/${props.id}/reviews`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                rating: newReviewData.value.rating,
                site_id: parseInt(props.id),
                comment: newReviewData.value.comment || "",
            }),
        });

        showNotification("Reseña enviada exitosamente.", "success");
        handleCloseReviewModal();
        await fetchReviews(currentPage.value);
    } catch (err) {
        if (err.code === "REVIEWS_DISABLED" || err.status === 403) {
            isReviewModalOpen.value = false;
            
            // showNotification("Error, las reseñas están desactivadas.", "error");

            await fetchReviewFlags();

            showNotification("Error, las reseñas están desactivadas.", "error");
            
            // (Fallback de seguridad): Asegurar el estado local en caso de un 403 genérico o fallo en fetchReviewFlags.
            if (!areReviewsEnabled.value) {
                areReviewsEnabled.value = false;
            }

        } else {
            showNotification("No se pudo enviar la reseña.", "error");
        }
    } finally {
        isSubmittingReview.value = false;
    }
};

// Edit Review
const handleOpenEditModal = (review) => {
    reviewToEdit.value = { ...review };
    isEditModalOpen.value = true;
};

const handleCloseEditModal = () => {
    isEditModalOpen.value = false;
    reviewToEdit.value = null;
};

const handleSaveEditedReview = async (updatedReview) => {
    try {
        await fetchData(`/sites/${props.id}/reviews/${updatedReview.id}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                rating: updatedReview.rating,
                comment: updatedReview.comment,
            }),
        });
        showNotification("Edición pendiente de moderación.", "success");
        await fetchReviews(currentPage.value);
    } catch {
        showNotification("No se pudo actualizar la reseña.", "error");
    } finally {
        handleCloseEditModal();
    }
};

// Delete Review
const handleOpenDeleteModal = (reviewId) => {
    reviewToDeleteId.value = reviewId;
    isDeleteModalOpen.value = true;
};

const handleCloseDeleteModal = () => {
    isDeleteModalOpen.value = false;
    reviewToDeleteId.value = null;
};

const handleDeleteReview = async () => {
    if (!reviewToDeleteId.value) return;

    try {
        await fetchData(
            `/sites/${props.id}/reviews/${reviewToDeleteId.value}`,
            {
                method: "DELETE",
            },
        );
        showNotification("Reseña eliminada correctamente.", "success");
        await fetchReviews(currentPage.value);
    } catch {
        showNotification("No se pudo eliminar la reseña.", "error");
    } finally {
        handleCloseDeleteModal();
    }
};

// --- State: Auth & User ---
const currentUser = ref(null);
const isGoogleAuthModalOpen = ref(false);
const currentUrl = ref(window.location.href);

const fetchCurrentUser = async () => {
    const token = localStorage.getItem("jwt_token");
    if (!token) {
        currentUser.value = null;
        return;
    }
    try {
        currentUser.value = await fetchData("/auth/me");
    } catch {
        currentUser.value = null;
    }
};

const triggerAuthRequirement = (action) => {
    localStorage.setItem("pending_action", action);
    localStorage.setItem("pending_site_id", props.id);
    nextTick(() => (isGoogleAuthModalOpen.value = true));
};

const handlePendingActions = async () => {
    const savedAction = localStorage.getItem("pending_action");
    const savedSiteId = localStorage.getItem("pending_site_id");

    if (savedAction && savedSiteId == props.id) {
        if (savedAction === "review") {
            isReviewModalOpen.value = true;
        } else if (savedAction === "favorite") {
            await toggleFavorite();
        }
        // Clean up
        localStorage.removeItem("pending_action");
        localStorage.removeItem("pending_site_id");
        isGoogleAuthModalOpen.value = false;
    }
};

// --- Lifecycle ---

onMounted(async () => {
    await Promise.all([
        fetchReviewFlags(),
        fetchCurrentUser(),
        fetchSiteDetails(),
        checkFavoriteStatus(),
        fetchReviews(1),
    ]);
});

// Watch for user login to execute pending actions
watch(currentUser, (newUser) => {
    if (newUser) {
        handlePendingActions();
    }
});
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
    transition: opacity 0.4s ease;
}
.fade-enter-from,
.fade-leave-to {
    opacity: 0;
}

@keyframes fadeIn {
    from {
        opacity: 0;
    }
    to {
        opacity: 1;
    }
}
</style>
