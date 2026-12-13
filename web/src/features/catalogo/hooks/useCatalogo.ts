import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import * as catalogoApi from '../api/catalogoApi'
import { type EquipamentoCreateInput, type GeracaoCreateInput } from '../types/catalogo'

export const catalogoKeys = {
  equipamentos: ['equipamentos'] as const,
  geracoes: ['geracoes'] as const,
  tarifas: ['tarifas'] as const,
}

export function useEquipamentos() {
  return useQuery({ queryKey: catalogoKeys.equipamentos, queryFn: catalogoApi.listEquipamentos })
}
export function useGeracoes() {
  return useQuery({ queryKey: catalogoKeys.geracoes, queryFn: catalogoApi.listGeracoes })
}
export function useTarifas() {
  return useQuery({ queryKey: catalogoKeys.tarifas, queryFn: catalogoApi.listTarifas })
}

export function useCreateEquipamento() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (input: EquipamentoCreateInput) => catalogoApi.createEquipamento(input),
    onSuccess: () => qc.invalidateQueries({ queryKey: catalogoKeys.equipamentos }),
  })
}
export function useDeleteEquipamento() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => catalogoApi.deleteEquipamento(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: catalogoKeys.equipamentos }),
  })
}
export function useCreateGeracao() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (input: GeracaoCreateInput) => catalogoApi.createGeracao(input),
    onSuccess: () => qc.invalidateQueries({ queryKey: catalogoKeys.geracoes }),
  })
}
export function useDeleteGeracao() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => catalogoApi.deleteGeracao(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: catalogoKeys.geracoes }),
  })
}
