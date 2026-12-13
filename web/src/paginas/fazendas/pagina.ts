import { Tractor } from 'lucide-react'

import { CatalogoPage } from '@/features/catalogo/pages/CatalogoPage'
import { FazendaDashboardPage } from '@/features/fazendas/pages/FazendaDashboardPage'
import { FazendasPage } from '@/features/fazendas/pages/FazendasPage'
import { SerieHorariaPage } from '@/features/fazendas/pages/SerieHorariaPage'

import type { Pagina } from '../registro'

// Telas do fems-ui (src/features/), ligadas à nossa camada de serviço (fase 10.3).
const pagina: Pagina = {
  nome: 'Dados e fazendas',
  rota: '/fazendas',
  icone: Tractor,
  posicao: 20,
  componente: FazendasPage,
  subrotas: [
    { rota: '/fazendas/$id', componente: FazendaDashboardPage },
    { rota: '/fazendas/$id/serie', componente: SerieHorariaPage },
    { rota: '/catalogo', componente: CatalogoPage },
  ],
}
export default pagina
