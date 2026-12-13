import { z } from 'zod'

import { AREAS, TIPO_GERACAO, TIPO_HORARIO } from '@/shared/domain'

// ---- Equipamento ----
export const equipamentoSchema = z.object({
  id: z.string(),
  area: z.enum(AREAS),
  equipamento: z.string(),
  potencia_kw: z.coerce.number(),
  qtd_peq: z.coerce.number(),
  qtd_med: z.coerce.number(),
  qtd_grande: z.coerce.number(),
  perfil_horario: z.array(z.number()),
  created_at: z.string(),
  updated_at: z.string(),
})
export type Equipamento = z.infer<typeof equipamentoSchema>

export const equipamentoCreateSchema = z.object({
  // id omitido de propósito: o backend gera no formato PREFIX-NN pela área.
  area: z.enum(AREAS),
  equipamento: z.string().min(1).max(100),
  potencia_kw: z.number().positive(),
  qtd_peq: z.number().nonnegative(),
  qtd_med: z.number().nonnegative(),
  qtd_grande: z.number().nonnegative(),
  perfil_horario: z.array(z.number().min(0).max(1)).length(24),
})
export type EquipamentoCreateInput = z.infer<typeof equipamentoCreateSchema>

// ---- Geração ----
export const geracaoSchema = z.object({
  id: z.string(),
  tipo: z.enum(TIPO_GERACAO),
  pot_nominal_kwp: z.coerce.number(),
  eficiencia_pct: z.coerce.number(),
  ref_conversao: z.coerce.number(),
  gen_max_kw: z.coerce.number(),
  gen_min_kw: z.coerce.number(),
  created_at: z.string(),
  updated_at: z.string(),
})
export type Geracao = z.infer<typeof geracaoSchema>

export const geracaoCreateSchema = z.object({
  id: z.string().min(1).max(20),
  tipo: z.enum(TIPO_GERACAO),
  pot_nominal_kwp: z.number().positive(),
  eficiencia_pct: z.number().positive().max(100),
  ref_conversao: z.number().positive(),
  gen_max_kw: z.number().positive(),
  gen_min_kw: z.number().nonnegative(),
})
export type GeracaoCreateInput = z.infer<typeof geracaoCreateSchema>

// ---- Tarifa (read) ----
export const tarifaHoraSchema = z.object({
  id: z.number(),
  tarifa_id: z.number(),
  hora: z.number(),
  preco_kwh: z.coerce.number(),
  tipo: z.enum(TIPO_HORARIO),
})
export const tarifaSchema = z.object({
  id: z.number(),
  nome: z.string(),
  moeda: z.string(),
  created_at: z.string(),
  updated_at: z.string(),
  horas: z.array(tarifaHoraSchema),
})
export type Tarifa = z.infer<typeof tarifaSchema>
