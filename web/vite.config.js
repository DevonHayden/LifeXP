import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react()],
  // A fixed address, so GitHub Codespaces can find the running app.
  server: {
    host: "127.0.0.1", port: 5173, strictPort: true, allowedHosts: [".app.github.dev"],
    // Passes anything under /api to the Python server.
    proxy: { "/api": "http://127.0.0.1:8000" },
  },
  test: { environment: "jsdom" },
});
