import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

/** Local stand-in for the Vercel function api/dl.ts (no CDN cache, no allowlist). */
const metaProxy = {
  '/api/dl': {
    target: 'https://api.deadlock-api.com',
    changeOrigin: true,
    rewrite: (path: string) => path.replace(/^\/api\/dl/, ''),
  },
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: { proxy: metaProxy },
  preview: { proxy: metaProxy },
})
