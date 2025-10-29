import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
// import path from 'path' // Removido para compatibilidade browser

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
  '@': new URL('./src', import.meta.url).pathname,
    },
  },
  server: {
    port: 5173,
    host: true,
    strictPort: true,
    watch: {
      usePolling: true,
    },
  },
  preview: {
    port: 5173,
    host: true,
    strictPort: true,
  },
})