import { createApp } from "vue";
import App from "./App.vue";
import router from "./router";
import "./styles/tokens.css";
import "./styles/layout.css";
import "./styles/controls.css";
import "./styles/cards.css";
import "./styles/overlays.css";

/**
 * Точка входа SPA «Кухни мира»: монтирует Vue 3 приложение и маршрутизатор.
 */
createApp(App).use(router).mount("#app");
