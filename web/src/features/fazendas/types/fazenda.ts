import { z } from 'zod'

import { AREAS, PORTES, STATUS_CARGA, TIPO_CARGA, TIPO_HORARIO } from '@/shared/domain'

// Decimais chegam como string (Pydantic serializa Decimal como string) → coerce.

export const fazendaCargaSchema = z.object({
  carga: z.string(),
  tipo: z.enum(TIPO_CARGA),
  cons_max_kw: z.coerce.number(),
  cons_min_kw: z.coerce.number(),
  status: z.enum(STATUS_CARGA),
})
export type FazendaCarga = z.infer<typeof fazendaCargaSchema>

export const overrideReadSchema = z.object({
  equipamento_id: z.string(),
  qtd: z.coerce.number().nullable(),
  potencia_kw: z.coerce.number().nullable(),
  perfil_horario: z.array(z.number()).nullable(),
})

export const fazendaSchema = z.object({
  id: z.string(),
  nome: z.string(),
  tamanho_ha: z.coerce.number(),
  tipo: z.enum(PORTES),
  tem_escritorio: z.boolean(),
  tem_cozinha: z.boolean(),
  tem_quarto: z.boolean(),
  tem_irrigacao: z.boolean(),
  id_solar: z.string().nullable(),
  id_eolica: z.string().nullable(),
  id_bateria: z.string().nullable(),
  tarifa: z.string(),
  seed: z.number(),
  ano: z.number(),
  created_at: z.string(),
  updated_at: z.string(),
  cargas: z.array(fazendaCargaSchema),
  overrides: z.array(overrideReadSchema),
})
export type Fazenda = z.infer<typeof fazendaSchema>

export const resumoMesSchema = z.object({
  id_fazenda: z.string(),
  mes: z.number(),
  consumo_kwh: z.coerce.number(),
  geracao_kwh: z.coerce.number(),
  saldo_rede_kwh: z.coerce.number(),
  custo_total_rs: z.coerce.number(),
  custo_ponta_rs: z.coerce.number(),
  custo_fora_ponta_rs: z.coerce.number(),
  bateria_descarga_kwh: z.coerce.number(),
  saldo_liquido_kwh: z.coerce.number(),
})
export type ResumoMes = z.infer<typeof resumoMesSchema>

export const rankingItemSchema = z.object({
  area: z.enum(AREAS),
  equipamento_id: z.string(),
  equipamento: z.string(),
  kwh_ano: z.coerce.number(),
  pct_area: z.coerce.number(),
  custo_ano: z.coerce.number(),
})
export type RankingItem = z.infer<typeof rankingItemSchema>

export const rankingSchema = z.object({
  por_area: z.record(z.string(), z.array(rankingItemSchema)),
})
export type Ranking = z.infer<typeof rankingSchema>

export const faturaHoraSchema = z.object({
  id_fazenda: z.string(),
  data_hora: z.string(),
  mes: z.number(),
  hora: z.number(),
  consumo_kwh: z.coerce.number(),
  geracao_kwh: z.coerce.number(),
  saldo_rede_kwh: z.coerce.number(),
  tarifa_rs: z.coerce.number(),
  custo_rs: z.coerce.number(),
  tipo_horario: z.enum(TIPO_HORARIO),
  bateria_descarga_kwh: z.coerce.number(),
  saldo_liquido_kwh: z.coerce.number(),
})
export type FaturaHora = z.infer<typeof faturaHoraSchema>

// ---- Payload de criação (formulário) ----
export const fazendaCreateSchema = z.object({
  // id omitido de propósito: o backend gera no formato FAZ-NNN.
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
