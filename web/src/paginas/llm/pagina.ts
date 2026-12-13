import { MessagesSquare } from 'lucide-react'

import type { Pagina } from '../registro'
import { LlmPage } from './LlmPage'

const pagina: Pagina = { nome: 'LLM', rota: '/llm', icone: MessagesSquare, posicao: 80, componente: LlmPage }
export default pagina
