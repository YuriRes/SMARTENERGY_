import { useNavigate } from '@tanstack/react-router'
import { useState } from 'react'
import { toast } from 'sonner'

import { Carregando, ErroApi } from '@/componentes/Aviso'
import { GraficoCurvas } from '@/componentes/GraficoCurvas'
import { TabelaControladores } from '@/componentes/TabelaControladores'
import { dataHora, duracao, reais } from '@/componentes/formatos'
import { useCriarJob, useRun } from '@/componentes/hooks'
import { ApiError } from '@/infra/api/client'
import { Button } from '@/shadcn/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { Select } from '@/shadcn/ui/select'

type Metrica = 'custo' | 'reward' | 'epsilon'

export function ResumoDoRun({ runId }: { runId: string }) {
  const run = useRun(runId)
  const criarJob = useCriarJob()
  const navegar = useNavigate()
  const [metrica, setMetrica] = useState<Metrica>('custo')

  if (run.isLoading) return <Carregando />
  if (run.isError || !run.data) return <ErroApi erro={run.error} />
  const { resumo, meta, avaliacao, curva, arquivos } = run.data
  const rastro = (meta.rastreio ?? {}) as Record<string, unknown>
  const git = (rastro.git ?? {}) as Record<string, unknown>

  function avaliar() {
    criarJob.mutate(
      { tipo: 'avaliacao', parametros: { run_id: runId } },
      {
        onSuccess: (j) => {
          toast.success(`Avaliação na fila (job ${j.job_id})`)
          navegar({ to: '/jobs' })
        },
        onError: (e) => toast.error(e instanceof ApiError ? e.message : 'Falha ao criar o job'),
      },
    )
  }

  const info: [string, string][] = [
    ['Criado em', dataHora(resumo.criado_em)],
    ['Episódios', resumo.n_episodios?.toLocaleString('pt-BR') ?? '—'],
    ['Duração do treino', duracao(resumo.duracao_s)],
    ['Melhor custo médio (seleção)', reais(resumo.melhor_custo_medio)],
    ['Fonte de dados', resumo.fonte_dados ?? '—'],
    ['Seed', resumo.seed?.toString() ?? '—'],
    ['Commit', `${String(git.commit ?? '—').slice(0, 10)}${resumo.sujo ? ' (sujo)' : ''}`],
    ['Config', String(rastro.arquivo_config ?? 'padrão')],
    ['Período avaliado', resumo.periodo_avaliado ?? '—'],
  ]

  return (
    <div className="grid gap-sizes-large xl:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
      <div className="flex flex-col gap-sizes-large">
        <Card>
          <CardHeader>
            <CardTitle>Avaliação por controlador</CardTitle>
            <CardDescription>
              Médias diárias no período avaliado
              {avaliacao?.divisao ? ` (teste da divisão ${String(avaliacao.divisao)})` : ' (sem divisão: não citável)'}.
            </CardDescription>
          </CardHeader>
          <CardContent>
            {resumo.avaliacao ? (
              <TabelaControladores avaliacao={resumo.avaliacao} />
            ) : (
              <div className="flex flex-col items-start gap-sizes-micro text-surface-on-surface-variant">
                Este run ainda não tem avaliacao.json (runs antigos não gravavam).
                {resumo.origem === 'local' && (
                  <Button size="sm" onClick={avaliar} disabled={criarJob.isPending}>
                    Avaliar agora
                  </Button>
                )}
              </div>
            )}
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex-row items-start justify-between">
            <div className="flex flex-col gap-sizes-nano">
              <CardTitle>Curva de aprendizado</CardTitle>
              <CardDescription>
                {curva
                  ? `${curva.n_episodios.toLocaleString('pt-BR')} episódios; cada ponto é a média de ${curva.episodios_por_ponto}.`
                  : 'Sem curva neste run.'}
              </CardDescription>
            </div>
            <Select className="w-40" value={metrica} onChange={(e) => setMetrica(e.target.value as Metrica)}>
              <option value="custo">Custo (R$)</option>
              <option value="reward">Reward</option>
              <option value="epsilon">Epsilon</option>
            </Select>
          </CardHeader>
          <CardContent>{curva && <GraficoCurvas series={[{ nome: runId, curva }]} metrica={metrica} />}</CardContent>
        </Card>
      </div>
      <Card>
        <CardHeader>
          <CardTitle>{resumo.rotulo || resumo.run_id}</CardTitle>
          <CardDescription>
            {resumo.origem === 'local' ? 'outputs/runs' : 'resultados/runs (arquivado)'}/{resumo.run_id}
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-sizes-base">
          <dl className="grid grid-cols-[auto_1fr] gap-x-sizes-base gap-y-sizes-nano text-span-lg">
            {info.map(([k, v]) => (
              <div key={k} className="contents">
                <dt className="text-surface-on-surface-variant">{k}</dt>
                <dd className="break-all">{v}</dd>
              </div>
            ))}
          </dl>
          <details>
            <summary className="cursor-pointer text-span-lg text-primary-primary">Arquivos ({arquivos.length})</summary>
            <ul className="mt-sizes-micro text-span">
              {arquivos.map((a) => (
                <li key={a}>{a}</li>
              ))}
            </ul>
          </details>
          <details>
            <summary className="cursor-pointer text-span-lg text-primary-primary">meta.json completo</summary>
            <pre className="mt-sizes-micro max-h-[420px] overflow-auto rounded-radius-md bg-surface-surface-container-lowest p-sizes-base text-span">
              {JSON.stringify(meta, null, 2)}
            </pre>
          </details>
        </CardContent>
      </Card>
    </div>
  )
}
