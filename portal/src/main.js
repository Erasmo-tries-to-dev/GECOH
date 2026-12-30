import { createApp } from "vue";
import router from "./router";
import App from "./App.vue";

// --- Global Styles ---
import "./style.css";
import "leaflet/dist/leaflet.css";

// --- App Initialization ---
const app = createApp(App);

// --- Plugins ---
app.use(router);

// --- Global Error Handling (Optional but Recommended) ---
app.config.errorHandler = (err, instance, info) => {
  console.error("Global Vue Error:", err);
  console.error("Info:", info);
  // Aquí podrías enviar el error a un servicio de logs como Sentry
};

// --- Mount ---
app.mount("#app");
