import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
import { fileURLToPath, URL } from 'node:url'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    host: '0.0.0.0',
    port: 5173,
    watch: {
      usePolling: true
    },
    proxy: {
      '/api': {
        target: 'http://backend:8000', // Docker Service Name
        changeOrigin: true
      },
      '/media': {
        target: 'http://backend:8000',
        changeOrigin: true
      },
      '/socket.io': {
        target: 'http://backend:8000',
        ws: true,
        changeOrigin: true
      }
    }
  }
})
