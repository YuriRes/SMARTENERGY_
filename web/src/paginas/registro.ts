// Páginas do dashboard (plano da etapa 10, §5): cada pasta em src/paginas/<nome>/ tem um
// pagina.ts que exporta a descrição abaixo. O menu e as rotas são montados daqui;
// para criar uma página nova, basta criar a pasta (não há lista central para editar).
import type { LucideIcon } from 'lucide-react'
import type { FunctionComponent } from 'react'

export interface Pagina {
  /** Nome no menu. */
  nome: string
  /** Caminho da rota, ex.: '/resultados'. A página inicial usa '/'. */
  rota: string
  icone: LucideIcon
  /** Ordem no menu (menor primeiro). */
  posicao: number
  componente: FunctionComponent
  /** Rotas extras da página, fora do menu (ex.: '/fazendas/$id'). */
  subrotas?: { rota: string; componente: FunctionComponent }[]
}

const modulos = import.meta.glob<{ default: Pagina }>('./*/pagina.ts', { eager: true })

export const PAGINAS: Pagina[] = Object.values(modulos)
  .map((m) => m.default)
  .sort((a, b) => a.posicao - b.posicao)
