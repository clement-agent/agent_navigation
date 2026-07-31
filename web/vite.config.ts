import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Le backend FastAPI sert `frontend/index.html` sur `/` et monte `frontend/`
// sur `/static`. On construit donc l'app dans `../frontend` avec un base
// `/static/` pour que les assets (JS/CSS) soient résolus via le mount statique,
// sans aucune modification du backend.
export default defineConfig({
  plugins: [react()],
  base: "/static/",
  build: {
    outDir: "../frontend",
    emptyOutDir: true,
    assetsDir: "assets",
  },
  server: {
    proxy: {
      "/api": "http://127.0.0.1:8000",
    },
  },
});
