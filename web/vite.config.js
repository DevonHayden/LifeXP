import react from "@vitejs/plugin-react";
import { viteSingleFile } from "vite-plugin-singlefile";
import { defineConfig } from "vitest/config";

export default defineConfig(({ mode }) => ({
  // "single-file" puts the whole app in one HTML file, for sharing a preview.
  plugins: [react(), mode === "single-file" && viteSingleFile()],
  // A fixed address, so GitHub Codespaces can find the running app.
  server: { host: "127.0.0.1", port: 5173, strictPort: true, allowedHosts: [".app.github.dev"] },
  test: { environment: "jsdom" },
}));
