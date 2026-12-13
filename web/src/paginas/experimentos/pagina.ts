import { FlaskConical } from 'lucide-react'

import type { Pagina } from '../registro'
import { ExperimentosPage } from './ExperimentosPage'

const pagina: Pagina = { nome: 'Experimentos', rota: '/experimentos', icone: FlaskConical, posicao: 50, componente: ExperimentosPage }
export default pagina
