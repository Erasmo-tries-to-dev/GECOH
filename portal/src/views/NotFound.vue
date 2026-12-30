<template>
    <main class="flex items-center justify-center min-h-screen bg-gray-100 p-4">
        <div
            class="flex flex-col lg:flex-row w-full max-w-4xl bg-white shadow-xl rounded-lg overflow-hidden"
        >
            <!-- Image Section -->
            <div class="w-full lg:w-1/2">
                <img
                    src="/images/alf-404-en.png"
                    alt="Ilustración de página no encontrada con temática espacial"
                    class="w-full h-full object-cover"
                />
            </div>

            <!-- Content Section -->
            <div
                class="w-full lg:w-1/2 p-8 md:p-12 flex flex-col justify-center"
            >
                <AlertTriangle class="w-12 h-12 text-red-500 mb-4" />

                <h1 class="text-5xl font-extrabold text-gray-900">
                    ¡Problemas, Willy!
                </h1>

                <p class="mt-2 text-xl text-gray-700 font-semibold">
                    Nos perdimos en el espacio.
                </p>

                <p class="mt-6 text-lg font-medium text-amber-600 italic">
                    "Creo que nos equivocamos de galaxia."
                </p>

                <p class="mt-4 text-gray-600">
                    La página que buscas no está en Melmac... ni aquí. Parece
                    que se ha perdido en el cosmos. Volvamos a un lugar seguro.
                </p>

                <router-link
                    :to="{ name: 'Home' }"
                    class="mt-8 inline-flex items-center gap-2 px-6 py-3 bg-amber-600 text-white font-bold rounded-lg shadow-lg hover:bg-amber-700 focus:outline-none focus:ring-4 focus:ring-amber-300 transition-all transform hover:scale-105 max-w-max"
                >
                    <Home class="w-5 h-5" />
                    <span>Volver a Casa</span>
                </router-link>
            </div>
        </div>
    </main>
</template>

<script setup>
import { AlertTriangle, Home } from "lucide-vue-next";
</script>
