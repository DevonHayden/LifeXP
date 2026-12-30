import react from "@vitejs/plugin-react";
import { viteSingleFile } from "vite-plugin-singlefile";
import { defineConfig } from "vitest/config";

export default defineConfig(({ mode }) => ({
  // "single-file" puts the whole app in one HTML file, for sharing a preview.
  plugins: [react(), mode === "single-file" && viteSingleFile()],
  test: { environment: "jsdom" },
}));
