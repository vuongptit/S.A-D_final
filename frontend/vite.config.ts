import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3005,
    proxy: {
      "/api/users": {
        target: "http://localhost:8001",
        changeOrigin: true,
      },
      "/api/products": {
        target: "http://localhost:8002",
        changeOrigin: true,
      },
      "/api/cart": {
        target: "http://localhost:8003",
        changeOrigin: true,
      },
      "/api/orders": {
        target: "http://localhost:8004",
        changeOrigin: true,
      },
    },
  },
});
