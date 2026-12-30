<template>
    <div class="relative w-full group">
        <!-- Search Icon -->
        <div
            class="absolute inset-y-0 left-0 flex items-center pl-3 pointer-events-none"
        >
            <Search
                class="w-5 h-5 text-gray-400 transition-colors duration-300 group-focus-within:text-amber-500"
                :stroke-width="2.5"
            />
        </div>

        <!-- Input Field -->
        <input
            type="text"
            v-model="model"
            placeholder="Buscar sitios históricos..."
            class="block w-full pl-10 pr-10 py-3 text-sm text-gray-900 border border-gray-300 rounded-xl bg-gray-50/90 shadow-sm placeholder:text-gray-400 focus:outline-none focus:ring-2 focus:ring-amber-500/50 focus:border-amber-500 focus:bg-white transition-all duration-300 ease-out"
            @keyup.enter="handleApply"
        />

        <!-- Clear Button with Transition -->
        <Transition
            enter-active-class="transition duration-200 ease-out"
            enter-from-class="opacity-0 scale-75"
            enter-to-class="opacity-100 scale-100"
            leave-active-class="transition duration-150 ease-in"
            leave-from-class="opacity-100 scale-100"
            leave-to-class="opacity-0 scale-75"
        >
            <button
                v-if="model"
                @click="handleClear"
                type="button"
                class="absolute inset-y-0 right-0 flex items-center pr-3 cursor-pointer text-gray-400 hover:text-gray-600 active:scale-90 transition-transform focus:outline-none"
                aria-label="Limpiar búsqueda"
            >
                <X class="w-5 h-5" :stroke-width="2.5" />
            </button>
        </Transition>
    </div>
</template>

<script setup>
import { Search, X } from "lucide-vue-next";

// --- Model ---
const model = defineModel({ default: "" });

// --- Emits ---
const emit = defineEmits(["search"]);

// --- Handlers ---
const handleApply = () => {
    emit("search", model.value);
};

const handleClear = () => {
    model.value = "";
};
</script>
