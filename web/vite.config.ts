import path from 'node:path'

import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// A API do FEMS roda em http://localhost:8000 sem CORS — em dev, o Vite faz proxy
// de /v1 e /health, então o frontend chama caminhos relativos e não precisa de CORS.
// FEMS_API define o alvo do proxy (aqui: 8010, pois 8000 é do servidor MCP).
const API = process.env.FEMS_API ?? 'http://localhost:8010'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: { '@': path.resolve(import.meta.dirname, 'src') },
  },
  server: {
    proxy: {
      '/v1': API,
      '/health': API,
    },
  },
})
