import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: {
    host: '0.0.0.0', // Listen on all interfaces for Docker
    port: 5173,
    watch: {
      usePolling: true // Needed for Windows Docker Mounts sometimes
    }
  }
})
