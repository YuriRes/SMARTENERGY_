import { z } from 'zod'

import { api } from '@/infra/api/client'

import {
  equipamentoSchema,
  geracaoSchema,
  tarifaSchema,
  type EquipamentoCreateInput,
  type GeracaoCreateInput,
} from '../types/catalogo'

const equipamentoListSchema = z.array(equipamentoSchema)
const geracaoListSchema = z.array(geracaoSchema)
const tarifaListSchema = z.array(tarifaSchema)

export function listEquipamentos() {
  return api.get('/v1/equipamentos').then((d) => equipamentoListSchema.parse(d))
}
export function createEquipamento(input: EquipamentoCreateInput) {
  // input já traz o perfil_horario (24 fatores) e NÃO traz id — o servidor gera o id.
  return api.post('/v1/equipamentos', input).then((d) => equipamentoSchema.parse(d))
}
export function deleteEquipamento(id: string) {
  return api.del(`/v1/equipamentos/${id}`)
}

export function listGeracoes() {
  return api.get('/v1/geracoes').then((d) => geracaoListSchema.parse(d))
}
export function createGeracao(input: GeracaoCreateInput) {
  return api.post('/v1/geracoes', input).then((d) => geracaoSchema.parse(d))
}
export function deleteGeracao(id: string) {
  return api.del(`/v1/geracoes/${id}`)
}

export function listTarifas() {
  return api.get('/v1/tarifas').then((d) => tarifaListSchema.parse(d))
}
