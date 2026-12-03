import react from "@vitejs/plugin-react";
import type { ViteUserConfig } from "vitest/config";

export default {
  plugins: [react()],
  publicDir: "../../images",
  build: {
    rolldownOptions: {
      input: ["index.html", "archive.html"],
    },
  },
  server: {
    host: "127.0.0.1",
    port: 5173,
  },
  test: {
    environment: "jsdom",
    setupFiles: "./src/test/setup.ts",
  },
} satisfies ViteUserConfig;
