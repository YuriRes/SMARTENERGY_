import { createRootRoute, createRoute, createRouter } from '@tanstack/react-router'

import { AppLayout } from '@/app/layouts/AppLayout'
import { CatalogoPage } from '@/features/catalogo/pages/CatalogoPage'
import { FazendaDashboardPage } from '@/features/fazendas/pages/FazendaDashboardPage'
import { FazendasPage } from '@/features/fazendas/pages/FazendasPage'
import { SerieHorariaPage } from '@/features/fazendas/pages/SerieHorariaPage'

const rootRoute = createRootRoute({ component: AppLayout })

const indexRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/',
  component: FazendasPage,
})
const dashboardRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/fazendas/$id',
  component: FazendaDashboardPage,
})
const serieRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/fazendas/$id/serie',
  component: SerieHorariaPage,
})
const catalogoRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/catalogo',
  component: CatalogoPage,
})

const routeTree = rootRoute.addChildren([indexRoute, dashboardRoute, serieRoute, catalogoRoute])

export const router = createRouter({ routeTree })

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router
  }
}
