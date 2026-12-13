import { createRootRoute, createRoute, createRouter } from '@tanstack/react-router'

import { AppLayout } from '@/app/layouts/AppLayout'
import { PAGINAS } from '@/paginas/registro'

// Rotas montadas a partir de src/paginas/*/pagina.ts (ver paginas/registro.ts).
const rootRoute = createRootRoute({ component: AppLayout })

const rotas = PAGINAS.flatMap((p) => [{ rota: p.rota, componente: p.componente }, ...(p.subrotas ?? [])]).map(
  (r) => createRoute({ getParentRoute: () => rootRoute, path: r.rota, component: r.componente }),
)

export const router = createRouter({ routeTree: rootRoute.addChildren(rotas) })

// Sem `declare module ... Register`: as rotas vêm do registro em tempo de execução,
// então os caminhos dos <Link> não são verificados pelo TypeScript.
