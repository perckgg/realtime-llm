import { fileURLToPath } from "node:url";
import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

const apiProxy = {
  "/api": {
    target: process.env.VITE_API_TARGET ?? "http://localhost:8000",
    changeOrigin: true,
    rewrite: (path: string) => path.replace(/^\/api/, ""),
  },
};

// `loadEnv(mode, cwd, "")` gộp `.env.<mode>` với `process.env` (process.env thắng),
// nên `vite build --mode pages` local và CI dùng chung một nguồn cấu hình (`.env.pages`).
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  return {
    base: env.VITE_BASE_PATH || "/",
    plugins: [react(), tailwindcss()],
    resolve: {
      alias: {
        "@": fileURLToPath(new URL("./src", import.meta.url)),
      },
    },
    build: {
      rollupOptions: {
        output: {
          manualChunks(id) {
            if (id.includes("node_modules/recharts") || id.includes("node_modules/d3-")) {
              return "vendor-charts";
            }
            if (id.includes("node_modules/@xyflow")) {
              return "vendor-graph";
            }
            if (id.includes("node_modules/react") || id.includes("node_modules/react-router")) {
              return "vendor-react";
            }
            return undefined;
          },
        },
      },
    },
    server: {
      host: true,
      port: 5173,
      strictPort: true,
      proxy: apiProxy,
    },
    preview: {
      host: true,
      port: 5173,
      strictPort: true,
      proxy: apiProxy,
    },
  };
});
