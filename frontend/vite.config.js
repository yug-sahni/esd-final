import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// The React app calls /api/* on its own origin; Vite forwards those calls to Spring Boot.
// The session (JSESSIONID) and XSRF-TOKEN cookies are set for "localhost", so they are
// shared between :5173 and :8080 and Google login on :8080 is visible to the app.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true,
    proxy: {
      '/api': { target: 'http://localhost:8080', changeOrigin: false },
    },
  },
});
