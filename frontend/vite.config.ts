import path from 'node:path'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        rewrite: (reqPath) => reqPath.replace(/^\/api/, ''),
      },
    },
  },
  resolve: {
    alias: {
      '@': path.resolve(import.meta.dirname, 'src'),
      '~types': path.resolve(import.meta.dirname, 'src/types'),
      '~components': path.resolve(import.meta.dirname, 'src/components'),
      '~features': path.resolve(import.meta.dirname, 'src/features'),
    },
  },
})
