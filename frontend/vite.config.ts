import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// In Docker, `localhost` here would be the frontend container — use backend hostname.
const apiProxyTarget =
  process.env.VITE_PROXY_API || 'http://localhost:5050'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  // Avoid EACCES in Docker when node_modules volume is root-owned from an older image
  cacheDir: '/tmp/vite-cache',
  server: {
    host: true,
    port: 5051,
    strictPort: true,
    // Docker bind-mounts: file events + HMR WebSocket often need explicit settings
    watch: { usePolling: true },
    hmr: { port: 5051, clientPort: 5051 },
    proxy: {
      '/api': {
        target: apiProxyTarget,
        changeOrigin: true,
      },
    },
  },
})
