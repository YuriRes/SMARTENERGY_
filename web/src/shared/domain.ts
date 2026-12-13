// Enums do domínio (espelham fems.domain.configuration.enums) como unions literais.
// Valores exatos como saem no JSON — atenção a acentos e espaços.

export const PORTES = ['Pequena', 'Média', 'Grande'] as const
export type Porte = (typeof PORTES)[number]

export const AREAS = ['escritorio', 'cozinha', 'quarto', 'irrigacao'] as const
export type Area = (typeof AREAS)[number]

export const AREA_LABEL: Record<Area, string> = {
  escritorio: 'Escritório',
  cozinha: 'Cozinha',
  quarto: 'Quarto',
  irrigacao: 'Irrigação',
}

export const TIPO_GERACAO = ['solar_fv', 'eolica'] as const
export type TipoGeracao = (typeof TIPO_GERACAO)[number]

export const TIPO_GERACAO_LABEL: Record<TipoGeracao, string> = {
  solar_fv: 'Solar FV',
  eolica: 'Eólica',
}

export const TIPO_CARGA = ['Agrícola', 'Sede', 'Armazenamento'] as const
export type TipoCarga = (typeof TIPO_CARGA)[number]

export const STATUS_CARGA = ['Ativo', 'Inativo'] as const
export type StatusCarga = (typeof STATUS_CARGA)[number]

export const TIPO_HORARIO = ['Ponta', 'Fora Ponta'] as const
export type TipoHorario = (typeof TIPO_HORARIO)[number]

export const MESES = [
  'Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez',
] as const

export function formatKwh(v: number): string {
  return v.toLocaleString('pt-BR', { maximumFractionDigits: 0 })
}

export function formatBRL(v: number): string {
  return v.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
}
