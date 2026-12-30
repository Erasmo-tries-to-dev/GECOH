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
            <!-- Click outside to close (Invisible overlay handled by parent container padding/flex,
                 but explicit overlay ensures click capture) -->
            <div class="absolute inset-0" @click="$emit('cancel')"></div>

            <!-- Modal Content -->
            <div
                class="relative bg-white rounded-2xl shadow-2xl p-8 w-full max-w-md border border-gray-100 transform transition-all"
            >
                <div
                    class="flex flex-col items-center justify-center space-y-6"
                >
                    <!-- Title / Header (Optional context) -->
                    <h3 class="text-xl font-semibold text-gray-800">
                        Iniciar Sesión
                    </h3>

                    <!-- Google Button -->
                    <button
                        @click="handleGoogleLogin"
                        class="flex items-center justify-center w-full py-3 px-4 bg-white border border-gray-300 rounded-xl shadow-sm hover:shadow-md hover:bg-gray-50 transition-all duration-200 font-medium text-gray-700 group"
                    >
                        <img
                            src="https://www.gstatic.com/firebasejs/ui/2.0.0/images/auth/google.svg"
                            alt="Google logo"
                            class="w-6 h-6 group-hover:scale-110 transition-transform duration-200"
                        />
                        <span class="ml-3">Continuar con Google</span>
                    </button>

                    <!-- Optional Message -->
                    <p
                        v-if="message"
                        class="text-gray-500 text-sm text-center leading-relaxed px-2"
                    >
                        {{ message }}
                    </p>

                    <!-- Divider -->
                    <div class="w-full border-t border-gray-100"></div>

                    <!-- Cancel Button -->
                    <button
                        @click="$emit('cancel')"
                        class="w-full py-2 text-gray-500 hover:text-gray-800 font-medium transition-colors text-sm"
                    >
                        Cancelar
                    </button>
                </div>
            </div>
        </div>
    </Transition>
</template>

<script setup>
import { API_BASE_URL } from "@/services/useApi";

// --- Props ---
const props = defineProps({
    redirectUrl: {
        type: String,
        required: true,
    },
    show: {
        type: Boolean,
        default: true,
    },
    message: {
        type: String,
        default: "",
    },
});

// --- Emits ---
defineEmits(["authenticated", "cancel"]);

// --- Logic ---
const handleGoogleLogin = () => {
    const encodedUrl = encodeURIComponent(props.redirectUrl);
    // Redirección directa al endpoint de backend que maneja OAuth
    window.location.href = `${API_BASE_URL}/login?redirect_url=${encodedUrl}`;
};
</script>
