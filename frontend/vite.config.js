import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    open: true,
    host: "0.0.0.0",
    allowedHosts: ["edith-unmanicured-valuably.ngrok-free.dev"],
    // proxy: {
    //   "/api": {
    //     target: "http://192.168.20.13:8800",
    //     changeOrigin: true,
    //     rewrite: (path) => path.replace(/^\/api/, ""),
    //   },
    // },
  },
});
