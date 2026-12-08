import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { mockBanHoc } from './dev/mockBanHoc';

const env = (globalThis as { process?: { env: Record<string, string | undefined> } }).process?.env ?? {};
const piUrl = env.PI_URL;
// Dữ liệu giả cho màn hình con, chỉ khi `MOCK_BAN_HOC=1 npm run dev` (plugin chỉ áp dụng lúc serve).
const dungMock = env.MOCK_BAN_HOC === '1';

export default defineConfig({
  base: '/ban-hoc/',
  plugins: [react(), tailwindcss(), ...(dungMock ? [mockBanHoc()] : [])],
  server: {
    proxy: {
      '/api': piUrl ?? 'http://pi-hoc-vui:8080',
    },
  },
});
