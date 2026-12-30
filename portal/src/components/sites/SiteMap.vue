<template>
    <div
        ref="mapContainerRef"
        class="h-[400px] w-full rounded-lg border border-gray-300 z-10 shadow-sm"
    ></div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from "vue";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

// --- Props & Emits ---
const props = defineProps({
    sites: {
        type: Array,
        required: true,
    },
    clickEnable: {
        type: Boolean,
        default: false,
    },
    clickRadius: {
        type: Number,
        default: 1100,
    },
    clickCircleColor: {
        type: String,
        default: "#e17100",
    },
    lat: {
        type: Number,
        default: null,
    },
    lon: {
        type: Number,
        default: null,
    },
});

const emit = defineEmits(["mapClick"]);

// --- Constants ---
// Configuración de rutas para iconos de Leaflet (Fix común en Vue/Vite)
L.Icon.Default.imagePath = "/images/leaflet/";

const ARGENTINA_BOUNDS = [
    [-57.057, -100.625],
    [-20.781, 10.748],
];

const ARGENMAP_URL =
    "https://wms.ign.gob.ar/geoserver/gwc/service/tms/1.0.0/capabaseargenmap@EPSG%3A3857@png/{z}/{x}/{-y}.png";
const DEFAULT_CENTER = [-34.93, -57.95]; // La Plata
const DEFAULT_ZOOM = 4;

// --- State ---
const mapContainerRef = ref(null);

// Variables de instancia de Leaflet (No reactivas para evitar overhead de Vue)
let mapInstance = null;
let markersLayerGroup = null;
let selectionLayerGroup = null;

// --- Logic: Initialization ---

const initializeMap = () => {
    if (!mapContainerRef.value) return;

    mapInstance = L.map(mapContainerRef.value, {
        center: DEFAULT_CENTER,
        zoom: DEFAULT_ZOOM,
        zoomControl: true,
        maxBounds: ARGENTINA_BOUNDS,
    });

    // Añadir capa de tiles (ArgenMap)
    L.tileLayer(ARGENMAP_URL, {
        minZoom: 4,
        maxZoom: 16,
        bounds: ARGENTINA_BOUNDS,
    }).addTo(mapInstance);

    // Inicializar grupos de capas
    markersLayerGroup = L.featureGroup().addTo(mapInstance);
    selectionLayerGroup = L.featureGroup().addTo(mapInstance);

    // Configurar eventos
    if (props.clickEnable) {
        setupMapClickListener();
    }
};

const setupMapClickListener = () => {
    mapInstance.on("click", (e) => {
        const { lat, lng } = e.latlng;

        drawSelectionCircle(lat, lng);
        emit("mapClick", e.latlng);
    });
};

// --- Logic: Rendering ---

/**
 * Dibuja los marcadores de los sitios históricos.
 */
const renderSiteMarkers = () => {
    if (!mapInstance || !markersLayerGroup) return;

    markersLayerGroup.clearLayers();

    props.sites.forEach((site) => {
        if (site.lat && site.lon) {
            const marker = L.marker([site.lat, site.lon]);
            marker.bindPopup(`<b>${site.name}</b><br>${site.des_short || ""}`);
            markersLayerGroup.addLayer(marker);
        }
    });
};

/**
 * Dibuja el círculo de selección (usuario o filtro).
 */
const drawSelectionCircle = (lat, lng) => {
    if (!mapInstance || !selectionLayerGroup) return;

    selectionLayerGroup.clearLayers();

    L.circle([lat, lng], {
        color: props.clickCircleColor,
        fillColor: props.clickCircleColor,
        fillOpacity: 0.2,
        radius: props.clickRadius,
    }).addTo(selectionLayerGroup);
};

/**
 * Ajusta la vista del mapa basándose en la prioridad:
 * 1. Coordenadas específicas (filtro activo).
 * 2. Un solo sitio (centrar en él).
 * 3. Múltiples sitios (ajustar límites).
 * 4. Default.
 */
const adjustMapView = () => {
    if (!mapInstance) return;

    // Caso 1: Coordenadas de filtro explícitas
    if (props.lat && props.lon) {
        mapInstance.setView([props.lat, props.lon], 14);
        return;
    }

    // Caso 2: Sitios en la lista
    const hasSites = props.sites.length > 0;

    if (hasSites) {
        if (
            props.sites.length === 1 &&
            props.sites[0].lat &&
            props.sites[0].lon
        ) {
            const site = props.sites[0];
            mapInstance.setView([site.lat, site.lon], 13);
        } else {
            // Verificar que el grupo tenga capas antes de hacer fitBounds
            if (markersLayerGroup.getLayers().length > 0) {
                mapInstance.fitBounds(markersLayerGroup.getBounds().pad(0.1));
            }
        }
    } else {
        // Caso 3: Default
        mapInstance.setView(DEFAULT_CENTER, DEFAULT_ZOOM);
    }
};

// --- Lifecycle & Watchers ---

onMounted(() => {
    initializeMap();

    // Carga inicial
    renderSiteMarkers();
    if (props.lat && props.lon) {
        drawSelectionCircle(props.lat, props.lon);
    }
    adjustMapView();
});

onBeforeUnmount(() => {
    if (mapInstance) {
        mapInstance.remove();
        mapInstance = null;
    }
});

// Observar cambios en los sitios para redibujar marcadores y ajustar vista
watch(
    () => props.sites,
    () => {
        renderSiteMarkers();
        adjustMapView();
    },
    { deep: true },
);

// Observar cambios en coordenadas (filtros externos) para mover el círculo y la vista
watch([() => props.lat, () => props.lon], ([newLat, newLon]) => {
    if (newLat && newLon) {
        drawSelectionCircle(newLat, newLon);
        adjustMapView();
    } else {
        // Si se limpian los filtros, limpiar el círculo
        if (selectionLayerGroup) selectionLayerGroup.clearLayers();
        adjustMapView();
    }
});
</script>
