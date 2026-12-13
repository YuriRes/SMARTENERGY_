import { ListChecks } from 'lucide-react'

import type { Pagina } from '../registro'
import { JobsPage } from './JobsPage'

const pagina: Pagina = { nome: 'Jobs', rota: '/jobs', icone: ListChecks, posicao: 60, componente: JobsPage }
export default pagina
