import { z } from 'zod'

import type { Modelo } from '@/infra/api/operacao'
import { PORTES, type Area, type StatusCarga, type TipoCarga, type TipoHorario } from '@/shared/domain'

// Tipos de leitura vêm do esquema da nossa API (operações listar_fazendas, simular_fazenda,
// serie_fazenda); só os enums são estreitados para os valores do domínio.
export type FazendaCarga = Omit<Modelo<'CargaFEMS'>, 'tipo' | 'status'> & {
  tipo: TipoCarga
  status: StatusCarga
}
export type Fazenda = Omit<Modelo<'Fazenda'>, 'cargas'> & { cargas: FazendaCarga[] }
export type ResumoMes = Modelo<'ResumoMesFEMS'>
export type RankingItem = Omit<Modelo<'ItemRankingFEMS'>, 'area'> & { area: Area }
export type Ranking = { por_area: Record<string, RankingItem[]> }
export type FaturaHora = Omit<Modelo<'FaturaHoraFEMS'>, 'tipo_horario'> & { tipo_horario: TipoHorario }

// ---- Payload de criação (formulário) ----
export const fazendaCreateSchema = z.object({
  // id omitido de propósito: o servidor gera no formato FAZ-NNN.
  nome: z.string().min(1, 'Obrigatório').max(150),
  tamanho_ha: z.number().positive('Deve ser > 0'),
  tipo: z.enum(PORTES),
  tem_escritorio: z.boolean(),
  tem_cozinha: z.boolean(),
  tem_quarto: z.boolean(),
  tem_irrigacao: z.boolean(),
  id_solar: z.string().optional(),
  id_eolica: z.string().optional(),
  id_bateria: z.string().optional(),
  tarifa: z.string().min(1),
  seed: z.number().int().nonnegative(),
  ano: z.number().int().min(1970).max(9999),
})
export type FazendaCreateInput = z.infer<typeof fazendaCreateSchema>

// Override é montado como estado local no diálogo (evita o problema de coerce em
// inputs numéricos vazios) e limpo antes do envio.
export type OverrideInput = {
  equipamento_id: string
  qtd?: number
  potencia_kw?: number
}
