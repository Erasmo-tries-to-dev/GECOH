<template>
    <Transition
        enter-active-class="transition duration-200 ease-out"
        enter-from-class="opacity-0 scale-95"
        enter-to-class="opacity-100 scale-100"
        leave-active-class="transition duration-150 ease-in"
        leave-from-class="opacity-100 scale-100"
        leave-to-class="opacity-0 scale-95"
    >
        <div
            v-if="show"
            class="fixed inset-0 z-50 flex items-center justify-center bg-gray-900/50 backdrop-blur-sm p-4"
            role="dialog"
            aria-modal="true"
        >
            <div
                class="bg-white p-6 rounded-xl shadow-2xl w-full max-w-sm border border-gray-100"
            >
                <h2 class="text-xl font-semibold mb-3 text-gray-800">
                    {{ title }}
                </h2>

                <p
                    class="text-gray-600 mb-6 whitespace-pre-line leading-relaxed"
                >
                    {{ message }}
                </p>

                <div class="flex justify-end space-x-3">
                    <button
                        @click="$emit('cancel')"
                        class="px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-gray-300"
                    >
                        {{ cancelText }}
                    </button>

                    <button
                        @click="$emit('confirm')"
                        class="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 font-medium transition-colors shadow-sm focus:outline-none focus:ring-2 focus:ring-red-500 focus:ring-offset-1"
                    >
                        {{ confirmText }}
                    </button>
                </div>
            </div>
        </div>
    </Transition>
</template>

<script setup>
// --- Props ---
defineProps({
    show: {
        type: Boolean,
        required: true,
    },
    title: {
        type: String,
        default: "Confirmar acción",
    },
    message: {
        type: String,
        default: "¿Estás seguro?",
    },
    confirmText: {
        type: String,
        default: "Confirmar",
    },
    cancelText: {
        type: String,
        default: "Cancelar",
    },
});

// --- Emits ---
defineEmits(["confirm", "cancel"]);
</script>
