import '@fontsource/roboto/400.css'
import '@fontsource/roboto/500.css'
import './index.css'

import { RouterProvider } from '@tanstack/react-router'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { Toaster } from 'sonner'

import { QueryProvider } from '@/infra/providers/QueryProvider'
import { router } from '@/infra/router/router'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryProvider>
      <RouterProvider router={router} />
      <Toaster richColors position="top-right" />
    </QueryProvider>
  </StrictMode>,
)
