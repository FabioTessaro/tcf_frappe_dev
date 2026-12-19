// Entry of the portal: create the app, install the providers in order, mount.
import "../styles/main.scss";

import { createApp } from "vue";

import { portalName } from "@shared/frappe";

import App from "./App.vue";
import { installProviders } from "./providers";

// The portal's name from Core Settings, when set (boot settings, CT-BOOT-001).
document.title = portalName(document.title);

const app = createApp(App);
installProviders(app);
app.mount("#app");
