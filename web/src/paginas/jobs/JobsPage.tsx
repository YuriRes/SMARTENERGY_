import { Link } from '@tanstack/react-router'
import { Plus } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { Carregando, ErroApi, Vazio } from '@/componentes/Aviso'
import { EstadoJob } from '@/componentes/EstadoJob'
import { dataHora } from '@/componentes/formatos'
import { useCancelarJob, useJobs } from '@/componentes/hooks'
import { ApiError } from '@/infra/api/client'
import { cn } from '@/shadcn/lib/utils'
import { Button } from '@/shadcn/ui/button'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'

import { LogDoJob } from './LogDoJob'

export function JobsPage() {
  const jobs = useJobs()
  const cancelar = useCancelarJob()
  const [selecionado, setSelecionado] = useState<string | null>(null)
  const lista = jobs.data?.jobs ?? []
  const atual = selecionado ?? lista[0]?.job_id ?? null

  function aoCancelar(id: string) {
    if (!window.confirm(`Cancelar o job ${id}?`)) return
    cancelar.mutate(id, {
      onSuccess: () => toast.success(`Job ${id} cancelado`),
      onError: (e) => toast.error(e instanceof ApiError ? e.message : 'Falha ao cancelar'),
    })
  }

  return (
    <div className="flex flex-col gap-sizes-large">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-h3 font-medium text-surface-on-surface">Jobs</h2>
          <p className="text-span text-surface-on-surface-variant">
            Treinos, avaliações, testes e protocolo rodam aqui, um por vez. Fechar o navegador não interrompe nada.
          </p>
        </div>
        <Link to="/experimentos">
          <Button>
            <Plus className="size-4" /> Novo experimento
          </Button>
        </Link>
      </div>
      {jobs.isLoading ? (
        <Carregando />
      ) : jobs.isError ? (
        <ErroApi erro={jobs.error} />
      ) : lista.length === 0 ? (
        <Vazio>Nenhum job ainda. Crie o primeiro em Experimentos (sugestão: treino com rapido.toml).</Vazio>
      ) : (
        <div className="grid gap-sizes-large xl:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
          <Table>
            <THead>
              <TR>
                <TH>Job</TH>
                <TH>Tipo</TH>
                <TH>Estado</TH>
                <TH>Criado</TH>
                <TH>Run</TH>
              </TR>
            </THead>
            <TBody>
              {lista.map((j) => (
                <TR
                  key={j.job_id}
                  onClick={() => setSelecionado(j.job_id)}
                  className={cn('cursor-pointer', j.job_id === atual && 'bg-primary-container/40')}
                >
                  <TD className="tabular-nums">{j.job_id}</TD>
                  <TD>{j.tipo}</TD>
                  <TD>
                    <EstadoJob estado={j.estado} />
                  </TD>
                  <TD>{dataHora(j.criado_em)}</TD>
                  <TD className="text-span">{j.run_id ?? '—'}</TD>
                </TR>
              ))}
            </TBody>
          </Table>
          {atual && <LogDoJob key={atual} jobId={atual} aoCancelar={aoCancelar} />}
        </div>
      )}
    </div>
  )
}
