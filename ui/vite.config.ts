import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    // in development, send every /api request to the FastAPI server
    proxy: { '/api': 'http://localhost:8000' },
  },
})