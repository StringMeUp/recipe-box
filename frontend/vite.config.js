import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  // Read the project's one shared .env (at the repo root) instead of frontend/.env.
  envDir: '..',
  test: {
    environment: 'jsdom',
    setupFiles: './src/setupTests.js',
  },
})
