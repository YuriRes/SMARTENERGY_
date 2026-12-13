import { ChartLine } from 'lucide-react'

import type { Pagina } from '../registro'
import { ResultadosPage } from './ResultadosPage'

const pagina: Pagina = { nome: 'Resultados', rota: '/resultados', icone: ChartLine, posicao: 70, componente: ResultadosPage }
export default pagina
