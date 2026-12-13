import { GitPullRequestArrow } from 'lucide-react'

import type { Pagina } from '../registro'
import { PropostasPage } from './PropostasPage'

const pagina: Pagina = {
  nome: 'Propostas',
  rota: '/propostas',
  icone: GitPullRequestArrow,
  posicao: 90,
  componente: PropostasPage,
}
export default pagina
