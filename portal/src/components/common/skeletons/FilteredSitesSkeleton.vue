<template>
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-5 animate-pulse">
        <!-- Left Column: Map & Links Skeleton -->
        <div class="lg:col-span-5 mt-10">
            <!-- Map Placeholder -->
            <div
                class="w-full h-[400px] lg:h-[600px] rounded-lg shadow-md bg-gray-300"
            ></div>

            <!-- Links List Placeholder -->
            <div
                class="mt-6 bg-white rounded-lg shadow-md border border-gray-200 lg:p-5 p-5"
            >
                <div class="h-6 w-1/2 bg-gray-300 rounded mb-5"></div>
                <div class="space-y-3">
                    <div class="h-4 w-full bg-gray-300 rounded"></div>
                    <div class="h-4 w-3/4 bg-gray-300 rounded"></div>
                    <div class="h-4 w-4/5 bg-gray-300 rounded"></div>
                </div>
            </div>
        </div>

        <!-- Right Column: Grid & Pagination Skeleton -->
        <div class="lg:col-span-7">
            <div class="my-6 lg:my-0 px-4">
                <!-- Cards Grid -->
                <div
                    class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-2 xl:grid-cols-3 gap-6"
                >
                    <SiteCardSkeleton v-for="n in 3" :key="n" />
                </div>

                <!-- Pagination -->
                <footer
                    class="flex items-center justify-between mt-8 pt-4 border-t border-gray-200"
                >
                    <div class="h-8 w-24 bg-gray-300 rounded-md"></div>
                    <div class="h-4 w-1/3 bg-gray-300 rounded"></div>
                    <div class="h-8 w-24 bg-gray-300 rounded-md"></div>
                </footer>
            </div>
        </div>
    </div>
</template>

<script setup>
import SiteCardSkeleton from "./SiteCardSkeleton.vue";
</script>
