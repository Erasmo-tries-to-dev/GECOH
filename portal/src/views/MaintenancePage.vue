<template>
    <div class="flex items-center justify-center min-h-screen bg-amber-50">
        <div
            class="bg-white rounded-2xl shadow-xl px-12 py-10 text-center max-w-xl animate-fade-in"
        >
            <!-- Logo -->
            <img
                src="/logo.png"
                alt="Logo Institucional"
                class="w-24 h-24 mx-auto mb-8 rounded-full border-4 border-amber-100 shadow-md object-cover"
            />

            <!-- Icon -->
            <div class="flex justify-center mb-6">
                <Wrench class="w-20 h-20 text-amber-600 animate-wiggle" />
            </div>

            <!-- Content -->
            <h1 class="text-3xl font-extrabold text-amber-700 mb-4">
                Sitio en Mantenimiento
            </h1>

            <p class="text-lg text-gray-700 leading-relaxed font-medium">
                {{ statusMessage }}
            </p>

            <p class="text-sm text-gray-400 mt-6">
                Por favor, volvé más tarde.
            </p>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { Wrench } from "lucide-vue-next";
import { useApi } from "@/services/useApi";

// --- Composables ---
const router = useRouter();
const { fetchData, error } = useApi();

// --- State ---
const statusMessage = ref("Verificando estado del sitio...");

// --- Logic ---

const handleActiveSystem = () => {
    router.push({ name: "Home" });
};

const handleMaintenanceMode = () => {
    // Intenta recuperar un mensaje específico del estado de navegación, si existe
    const historyStateMessage = window.history.state?.message;
    statusMessage.value =
        historyStateMessage ||
        "El portal se encuentra en mantenimiento. Por favor, intente más tarde.";
};

const handleServerError = () => {
    statusMessage.value =
        "El servidor no está disponible en este momento. Por favor, intente más tarde.";
};

const handleUnexpectedError = () => {
    statusMessage.value = "Ocurrió un error al verificar el estado del sitio.";
};

const checkSystemHealth = async () => {
    try {
        // Usamos un endpoint ligero o común para verificar conectividad
        await fetchData("/sites/most-visited");

        if (!error.value) {
            handleActiveSystem();
            return;
        }

        // Verificación de mensaje específico del backend (Magic String heredado del legacy)
        if (error.value === "El sitio está en mantenimiento.") {
            handleMaintenanceMode();
        } else {
            handleServerError();
        }
    } catch (e) {
        handleUnexpectedError();
    }
};

// --- Lifecycle ---

onMounted(() => {
    checkSystemHealth();
});
</script>

<style scoped>
/* Animaciones específicas que no están en la config default de Tailwind */
@keyframes wiggle {
    0% {
        transform: rotate(-10deg);
    }
    100% {
        transform: rotate(10deg);
    }
}

.animate-wiggle {
    animation: wiggle 1.4s ease-in-out infinite alternate;
}

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(15px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.animate-fade-in {
    animation: fadeIn 0.5s ease-out forwards;
}
</style>
