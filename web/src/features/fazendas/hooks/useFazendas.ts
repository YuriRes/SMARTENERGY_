import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import * as fazendasApi from '../api/fazendasApi'
import { type FazendaCreateInput, type OverrideInput } from '../types/fazenda'

export const fazendaKeys = {
  all: ['fazendas'] as const,
  detail: (id: string) => ['fazendas', id] as const,
  resumo: (id: string) => ['fazendas', id, 'resumo'] as const,
  ranking: (id: string) => ['fazendas', id, 'ranking'] as const,
  simulacao: (id: string) => ['fazendas', id, 'simulacao'] as const,
}

export function useFazendas() {
  return useQuery({ queryKey: fazendaKeys.all, queryFn: fazendasApi.listFazendas })
}

export function useFazenda(id: string) {
  return useQuery({ queryKey: fazendaKeys.detail(id), queryFn: () => fazendasApi.getFazenda(id) })
}

export function useResumo(id: string) {
  return useQuery({ queryKey: fazendaKeys.resumo(id), queryFn: () => fazendasApi.getResumo(id) })
}

export function useRanking(id: string) {
  return useQuery({ queryKey: fazendaKeys.ranking(id), queryFn: () => fazendasApi.getRanking(id) })
}

export function useSimulacao(id: string, enabled: boolean) {
  return useQuery({
    queryKey: fazendaKeys.simulacao(id),
    queryFn: () => fazendasApi.getSimulacao(id),
    enabled,
  })
}

export function useCreateFazenda() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (args: { input: FazendaCreateInput; overrides: OverrideInput[] }) =>
      fazendasApi.createFazenda(args.input, args.overrides),
    onSuccess: () => qc.invalidateQueries({ queryKey: fazendaKeys.all }),
  })
}

export function useDeleteFazenda() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => fazendasApi.deleteFazenda(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: fazendaKeys.all }),
  })
}
