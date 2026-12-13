import { useQueries } from '@tanstack/react-query'
import { useState } from 'react'

import { Carregando } from '@/componentes/Aviso'
import { GraficoCurvas } from '@/componentes/GraficoCurvas'
import { CORES_SERIES } from '@/componentes/cores'
import { NOMES_CONTROLADORES, deltaPct, duracao, numero, reais } from '@/componentes/formatos'
import { chaves } from '@/componentes/hooks'
import { chamar } from '@/infra/api/operacao'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { Select } from '@/shadcn/ui/select'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'

type Metrica = 'custo' | 'reward' | 'epsilon'

/** Comparação lado a lado: KPIs por controlador e curvas sobrepostas. */
export function ComparacaoRuns({ runIds }: { runIds: string[] }) {
  const [metrica, setMetrica] = useState<Metrica>('custo')
  const consultas = useQueries({
    queries: runIds.map((id) => ({ queryKey: chaves.run(id), queryFn: () => chamar('ler_run', { run_id: id }) })),
  })
  if (consultas.some((c) => c.isLoading)) return <Carregando />
  const detalhes = consultas.flatMap((c) => (c.data ? [c.data] : []))
  const nome = (d: (typeof detalhes)[number]) => d.resumo.rotulo || d.resumo.run_id

  const linhas: [string, (d: (typeof detalhes)[number]) => string][] = [
    ['Episódios', (d) => d.resumo.n_episodios?.toLocaleString('pt-BR') ?? '—'],
    ['Duração', (d) => duracao(d.resumo.duracao_s)],
    ['Seed', (d) => d.resumo.seed?.toString() ?? '—'],
    ['Fonte de dados', (d) => d.resumo.fonte_dados ?? '—'],
    ['Período avaliado', (d) => d.resumo.periodo_avaliado ?? '—'],
    ['Citável', (d) => (d.resumo.citavel ? 'sim' : 'não')],
    ...(['rl', 'heuristico', 'sem_agente'] as const).map(
      (c) =>
        [`Custo ${NOMES_CONTROLADORES[c]} (R$/dia)`, (d: (typeof detalhes)[number]) => reais(d.resumo.avaliacao?.[c]?.custo_r_dia)] as [
          string,
          (d: (typeof detalhes)[number]) => string,
        ],
    ),
    [
      'Δ RL vs heurístico',
      (d) => deltaPct(d.resumo.avaliacao?.heuristico?.custo_r_dia, d.resumo.avaliacao?.rl?.custo_r_dia),
    ],
    ['Rede RL (kWh/dia)', (d) => numero(d.resumo.avaliacao?.rl?.rede_kwh_dia)],
    ['Violações SoC RL / dia', (d) => numero(d.resumo.avaliacao?.rl?.violacoes_soc_dia)],
  ]

  return (
    <div className="flex flex-col gap-sizes-large">
      <Card>
        <CardHeader>
          <CardTitle>Comparação</CardTitle>
          <CardDescription>
            Só compare custos de runs avaliados no mesmo período e na mesma base; confira as linhas de cima.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Table>
            <THead>
              <TR>
                <TH />
                {detalhes.map((d, i) => (
                  <TH key={d.resumo.run_id} className="text-right">
                    <span style={{ color: CORES_SERIES[i % CORES_SERIES.length] }}>●</span> {nome(d)}
                  </TH>
                ))}
              </TR>
            </THead>
            <TBody>
              {linhas.map(([rotulo, valor]) => (
                <TR key={rotulo}>
                  <TD className="text-surface-on-surface-variant">{rotulo}</TD>
                  {detalhes.map((d) => (
                    <TD key={d.resumo.run_id} className="text-right tabular-nums">
                      {valor(d)}
                    </TD>
                  ))}
                </TR>
              ))}
            </TBody>
          </Table>
        </CardContent>
      </Card>
      <Card>
        <CardHeader className="flex-row items-start justify-between">
          <div className="flex flex-col gap-sizes-nano">
            <CardTitle>Curvas de aprendizado</CardTitle>
            <CardDescription>Eixo x em episódios; runs de tamanhos diferentes ficam alinhados.</CardDescription>
          </div>
          <Select className="w-40" value={metrica} onChange={(e) => setMetrica(e.target.value as Metrica)}>
            <option value="custo">Custo (R$)</option>
            <option value="reward">Reward</option>
            <option value="epsilon">Epsilon</option>
          </Select>
        </CardHeader>
        <CardContent>
          <GraficoCurvas
            series={detalhes.flatMap((d) => (d.curva ? [{ nome: nome(d), curva: d.curva }] : []))}
            metrica={metrica}
            altura={360}
          />
        </CardContent>
      </Card>
    </div>
  )
}
