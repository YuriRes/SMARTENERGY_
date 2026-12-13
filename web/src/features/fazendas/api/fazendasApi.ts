import { z } from 'zod'

import { api } from '@/infra/api/client'

import {
  fazendaSchema,
  faturaHoraSchema,
  rankingSchema,
  resumoMesSchema,
  type Fazenda,
  type FazendaCreateInput,
  type OverrideInput,
} from '../types/fazenda'

const fazendaListSchema = z.array(fazendaSchema)
const resumoListSchema = z.array(resumoMesSchema)
const faturaListSchema = z.array(faturaHoraSchema)

export function listFazendas(): Promise<Fazenda[]> {
  return api.get('/v1/fazendas').then((d) => fazendaListSchema.parse(d))
}

export function getFazenda(id: string): Promise<Fazenda> {
  return api.get(`/v1/fazendas/${id}`).then((d) => fazendaSchema.parse(d))
}

export function createFazenda(input: FazendaCreateInput, overrides: OverrideInput[]): Promise<Fazenda> {
  const body = {
    ...input,
    id_solar: input.id_solar || null,
    id_eolica: input.id_eolica || null,
    id_bateria: input.id_bateria || null,
    overrides: overrides.map((o) => ({
      equipamento_id: o.equipamento_id,
      ...(o.qtd !== undefined ? { qtd: o.qtd } : {}),
      ...(o.potencia_kw !== undefined ? { potencia_kw: o.potencia_kw } : {}),
    })),
  }
  return api.post('/v1/fazendas', body).then((d) => fazendaSchema.parse(d))
}

export function deleteFazenda(id: string): Promise<void> {
  return api.del(`/v1/fazendas/${id}`)
}

export function getResumo(id: string) {
  return api.get(`/v1/fazendas/${id}/resumo`).then((d) => resumoListSchema.parse(d))
}

export function getRanking(id: string) {
  return api.get(`/v1/fazendas/${id}/ranking-equipamentos`).then((d) => rankingSchema.parse(d))
}

export function getSimulacao(id: string) {
  return api.get(`/v1/fazendas/${id}/simulacao`).then((d) => faturaListSchema.parse(d))
}
