<template>
    <header class="bg-amber-800 text-white shadow-lg sticky top-0 z-50">
        <div class="max-w-7xl mx-auto flex items-center justify-between p-4">
            <!-- Logo & Brand -->
            <router-link
                to="/"
                class="flex-shrink-0 flex items-center gap-3 group"
            >
                <div
                    class="relative bg-white/10 p-1.5 rounded-full flex items-center justify-center border border-white/10 shadow-lg backdrop-blur-sm transition-all duration-300 group-hover:bg-white/20 group-hover:scale-105 group-hover:shadow-amber-900/20"
                >
                    <img
                        class="w-12 h-12 rounded-full object-cover shadow-sm"
                        src="/logo-plano.png"
                        alt="GECOH Logo"
                    />
                </div>

                <div class="hidden md:flex flex-col">
                    <span
                        class="text-3xl font-black tracking-tighter text-transparent bg-clip-text bg-gradient-to-b from-gray-400 via-amber-500 to-amber-600 drop-shadow-sm select-none leading-none"
                    >
                        GECOH
                    </span>
                    <span
                        class="text-[0.55rem] font-bold text-amber-200/80 uppercase tracking-[0.2em] leading-tight"
                    >
                        Patrimonio
                    </span>
                </div>
            </router-link>

            <!-- Desktop Filters -->
            <FilterDisplay class="hidden md:flex flex-1 justify-center px-8" />

            <!-- Right Actions -->
            <div class="flex items-center space-x-3">
                <!-- Mobile Search Toggle -->
                <button
                    @click="toggleMobileFilters"
                    class="md:hidden p-2 rounded-full focus:outline-none focus:ring-2 focus:ring-white/20 transition duration-150 bg-white/10 hover:bg-white/30"
                    aria-label="Buscar y Filtrar"
                >
                    <Search class="h-6 w-6" />
                </button>

                <!-- Auth Section -->
                <div class="relative" ref="dropdownContainer">
                    <!-- Login Button -->
                    <a
                        v-if="!isLoggedIn"
                        :href="loginUrl"
                        class="flex-shrink-0 flex items-center space-x-2 px-4 py-2 bg-white text-gray-800 font-semibold rounded-full shadow-md hover:bg-gray-100 transition duration-150 focus:outline-none focus:ring-2 focus:ring-white/70"
                    >
                        <img
                            class="h-5 w-5"
                            src="https://www.gstatic.com/firebasejs/ui/2.0.0/images/auth/google.svg"
                            alt="Google G Logo"
                        />
                        <span class="text-sm">Ingresar</span>
                    </a>

                    <!-- User Dropdown -->
                    <div v-else>
                        <button
                            @click="toggleDropdown"
                            class="relative z-10 block h-10 w-10 overflow-hidden rounded-full border-2 border-white/50 hover:ring-2 hover:ring-amber-300 focus:outline-none transition duration-150"
                        >
                            <img
                                :src="userProfileImage || DEFAULT_AVATAR"
                                alt="Avatar de Usuario"
                                class="h-full w-full object-cover"
                                referrerpolicy="no-referrer"
                            />
                        </button>

                        <!-- Dropdown Menu -->
                        <Transition
                            enter-active-class="transition ease-out duration-100"
                            enter-from-class="transform opacity-0 scale-95"
                            enter-to-class="transform opacity-100 scale-100"
                            leave-active-class="transition ease-in duration-75"
                            leave-from-class="transform opacity-100 scale-100"
                            leave-to-class="transform opacity-0 scale-95"
                        >
                            <div
                                v-show="isDropdownOpen"
                                class="absolute right-0 mt-2 w-48 rounded-md shadow-xl py-1 bg-white ring-1 ring-black/5 z-20 transform origin-top-right"
                            >
                                <router-link
                                    to="/perfil"
                                    @click="closeDropdown"
                                    class="flex items-center px-4 py-2 text-sm text-gray-700 hover:bg-amber-50 hover:text-amber-700 transition-colors"
                                >
                                    <User class="w-4 h-4 mr-2" />
                                    Ver Perfil
                                </router-link>

                                <div
                                    class="border-t border-gray-100 my-1"
                                ></div>

                                <button
                                    @click="handleLogout"
                                    class="w-full text-left flex items-center px-4 py-2 text-sm text-red-600 hover:bg-red-50 hover:text-red-700 transition-colors"
                                >
                                    <LogOut class="w-4 h-4 mr-2" />
                                    Cerrar Sesión
                                </button>
                            </div>
                        </Transition>
                    </div>
                </div>
            </div>
        </div>

        <!-- Mobile Filters Expandable -->
        <Transition
            enter-active-class="transition ease-out duration-200"
            enter-from-class="opacity-0 -translate-y-2"
            enter-to-class="opacity-100 translate-y-0"
            leave-active-class="transition ease-in duration-150"
            leave-from-class="opacity-100 translate-y-0"
            leave-to-class="opacity-0 -translate-y-2"
        >
            <div
                v-show="showMobileFilters"
                class="md:hidden p-4 bg-amber-700 border-t border-amber-600 shadow-inner"
            >
                <FilterDisplay class="flex-col-reverse" />
            </div>
        </Transition>
    </header>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from "vue";
import { Search, User, LogOut } from "lucide-vue-next";
import FilterDisplay from "@/components/sites/FilterDisplay.vue";

// --- Constants ---
const DEFAULT_AVATAR = "https://img.icons8.com/office/40/test-account.png";

// --- Props & Emits ---
const props = defineProps({
    isLoggedIn: {
        type: Boolean,
        required: true,
    },
    userProfileImage: {
        type: String,
        default: null,
    },
    loginUrl: {
        type: String,
        required: true,
    },
});

const emit = defineEmits(["logout"]);

// --- State ---
const isDropdownOpen = ref(false);
const showMobileFilters = ref(false);
const dropdownContainer = ref(null);

// --- Logic ---

const toggleDropdown = () => {
    isDropdownOpen.value = !isDropdownOpen.value;
};

const closeDropdown = () => {
    isDropdownOpen.value = false;
};

const toggleMobileFilters = () => {
    showMobileFilters.value = !showMobileFilters.value;
};

const handleLogout = () => {
    closeDropdown();
    emit("logout");
};

/**
 * Maneja el cierre del dropdown al hacer click fuera del componente.
 * Reemplaza la directiva v-click-outside o @click.away
 */
const handleClickOutside = (event) => {
    if (
        dropdownContainer.value &&
        !dropdownContainer.value.contains(event.target)
    ) {
        closeDropdown();
    }
};

// --- Lifecycle ---

onMounted(() => {
    document.addEventListener("click", handleClickOutside);
});

onUnmounted(() => {
    document.removeEventListener("click", handleClickOutside);
});
</script>
