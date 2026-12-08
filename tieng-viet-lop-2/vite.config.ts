import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';

const piUrl = (globalThis as { process?: { env: Record<string, string | undefined> } }).process?.env.PI_URL;

export default defineConfig({
  base: '/ban-hoc/',
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      '/api': piUrl ?? 'http://pi-hoc-vui:8080',
    },
  },
});
