import path from "path"
import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'


export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const iulsApiHost = env.VITE_IULS_API_HOST || "0.0.0.0"
  const iulsApiPort = env.VITE_IULS_API_PORT || "5000"
  return {
    plugins: [
      tailwindcss(),
      react()
    ],
    resolve: {
      alias: {
        "@": path.resolve(__dirname, "./src"),
      },
    },
    server: {
      proxy: {
        "/reports": {
          target: `http://${iulsApiHost}:${iulsApiPort}/reports`,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/iuls/, ''),
        },
      },
    },
  }
})