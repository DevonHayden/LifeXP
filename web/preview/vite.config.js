import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// The page is opened from a folder of files, so its links must be relative.
export default defineConfig({ plugins: [react()], base: "./", build: { outDir: "../dist-preview", emptyOutDir: true } });
