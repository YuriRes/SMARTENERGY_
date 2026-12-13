// Server state do dashboard (TanStack Query) sobre as operações da camada de serviço.
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { chamar, type Modelo } from '@/infra/api/operacao'

export const chaves = {
  runs: ['runs'] as const,
  run: (id: string) => ['run', id] as const,
  jobs: ['jobs'] as const,
  opcoes: ['opcoes'] as const,
}

export function useRuns() {
  return useQuery({ queryKey: chaves.runs, queryFn: () => chamar('listar_runs'), refetchInterval: 10_000 })
}

export function useRun(runId: string | null) {
  return useQuery({
    queryKey: chaves.run(runId ?? ''),
    queryFn: () => chamar('ler_run', { run_id: runId! }),
    enabled: !!runId,
  })
}

export function useAtualizarRun() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (e: Modelo<'EntradaAtualizarRun'>) => chamar('atualizar_run', e),
    onSuccess: (r) => {
      qc.invalidateQueries({ queryKey: chaves.runs })
      qc.invalidateQueries({ queryKey: chaves.run(r.run_id) })
    },
  })
}

export function useJobs() {
  return useQuery({ queryKey: chaves.jobs, queryFn: () => chamar('listar_jobs'), refetchInterval: 2_000 })
}

export function useOpcoes() {
  return useQuery({ queryKey: chaves.opcoes, queryFn: () => chamar('opcoes_experimento') })
}

export function useCriarJob() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (e: Modelo<'EntradaCriarJob'>) => chamar('criar_job', e),
    onSuccess: () => qc.invalidateQueries({ queryKey: chaves.jobs }),
  })
}

export function useCancelarJob() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (jobId: string) => chamar('cancelar_job', { job_id: jobId }),
    onSuccess: () => qc.invalidateQueries({ queryKey: chaves.jobs }),
  })
}

export function useApagarRun() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (runId: string) => chamar('apagar_run', { run_id: runId }),
    onSuccess: () => qc.invalidateQueries({ queryKey: chaves.runs }),
  })
}
