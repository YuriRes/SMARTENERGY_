import path from 'node:path'

import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Em dev, o Vite faz proxy de /api e /mcp para o servidor da bancada
// (python -m smarty_energy.api, porta 8020); o front chama caminhos relativos, sem CORS.
// BANCADA_API muda o alvo (ex.: a Spark por túnel).
const API = process.env.BANCADA_API ?? 'http://127.0.0.1:8020'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: { '@': path.resolve(import.meta.dirname, 'src') },
  },
  server: {
    proxy: {
      '/api': API,
      '/mcp': API,
    },
  },
})
