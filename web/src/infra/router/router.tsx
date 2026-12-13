import { createRootRoute, createRoute, createRouter } from '@tanstack/react-router'

import { AppLayout } from '@/app/layouts/AppLayout'
import { PAGINAS } from '@/paginas/registro'

// Rotas montadas a partir de src/paginas/*/pagina.ts (ver paginas/registro.ts).
// As telas do FEMS (features/fazendas, features/catalogo) voltam na fase 10.3,
// ligadas à nossa API.
const rootRoute = createRootRoute({ component: AppLayout })

const rotas = PAGINAS.map((p) =>
  createRoute({ getParentRoute: () => rootRoute, path: p.rota, component: p.componente }),
)

export const router = createRouter({ routeTree: rootRoute.addChildren(rotas) })

// Sem `declare module ... Register`: as rotas vêm do registro em tempo de execução,
// então os caminhos dos <Link> não são verificados pelo TypeScript.
