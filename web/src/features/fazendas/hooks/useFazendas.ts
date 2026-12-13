import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import * as fazendasApi from '../api/fazendasApi'
import { type FazendaCreateInput, type OverrideInput } from '../types/fazenda'

export const fazendaKeys = {
  all: ['fazendas'] as const,
  detail: (id: string) => ['fazendas', id] as const,
  simulacao: (id: string) => ['fazendas', id, 'simulacao'] as const,
  serie: (id: string, mes: number) => ['fazendas', id, 'serie', mes] as const,
}

export function useFazendas() {
  return useQuery({ queryKey: fazendaKeys.all, queryFn: fazendasApi.listFazendas })
}

export function useFazenda(id: string) {
  return useQuery({ queryKey: fazendaKeys.detail(id), queryFn: () => fazendasApi.getFazenda(id) })
}

/** Resumo mensal e ranking saem da mesma simulação anual. */
export function useSimulacao(id: string) {
  return useQuery({ queryKey: fazendaKeys.simulacao(id), queryFn: () => fazendasApi.getSimulacao(id) })
}

export function useSerie(id: string, mes: number) {
  return useQuery({ queryKey: fazendaKeys.serie(id, mes), queryFn: () => fazendasApi.getSerie(id, mes) })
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

export function useGerarDataset() {
  return useMutation({ mutationFn: (id: string) => fazendasApi.gerarDataset(id) })
}
