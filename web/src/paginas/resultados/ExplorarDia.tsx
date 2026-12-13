import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { Carregando } from '@/componentes/Aviso'
import { SemTrace } from '@/componentes/SemTrace'
import { COR_CONTROLADOR, eixo, dica } from '@/componentes/cores'
import { NOMES_CONTROLADORES, reais } from '@/componentes/formatos'
import { chamar } from '@/infra/api/operacao'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { Select } from '@/shadcn/ui/select'

const ORDEM = ['sem_agente', 'heuristico', 'rl']

function Grafico({ titulo, descricao, children }: { titulo: string; descricao?: string; children: React.ReactElement }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>{titulo}</CardTitle>
        {descricao && <CardDescription>{descricao}</CardDescription>}
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={260}>
          {children}
        </ResponsiveContainer>
      </CardContent>
    </Card>
  )
}

export function ExplorarDia({ runId }: { runId: string }) {
  const dias = useQuery({ queryKey: ['dias', runId], queryFn: () => chamar('listar_dias_run', { run_id: runId }), retry: false })
  const [escolhido, setEscolhido] = useState<number | null>(null)
  const [controlador, setControlador] = useState('rl')

  // Padrão: o dia de maior diferença heurístico − RL (como o dashboard antigo).
  const lista = dias.data?.dias ?? []
  const padrao = lista.length
    ? lista.reduce((m, d) => ((d.custos.heuristico ?? 0) - (d.custos.rl ?? 0) > (m.custos.heuristico ?? 0) - (m.custos.rl ?? 0) ? d : m)).dia
    : null
  const diaAtual = escolhido ?? padrao

  const dia = useQuery({
    queryKey: ['dia', runId, diaAtual],
    queryFn: () => chamar('explorar_dia', { run_id: runId, dia: diaAtual! }),
    enabled: diaAtual !== null,
  })

  if (dias.isLoading) return <Carregando />
  if (dias.isError) return <SemTrace runId={runId} erro={dias.error} />

  const ctrls = ORDEM.filter((c) => dia.data?.controladores[c])
  const horas = Array.from({ length: 24 }, (_, h) => h)
  const linha = (campo: string) =>
    horas.map((h) => {
      const r: Record<string, number> = { hora: h }
      for (const c of ctrls) r[c] = dia.data!.controladores[c][campo]?.[h] ?? 0
      return r
    })
  const sel = dia.data?.controladores[controlador]
  const energia = sel
    ? horas.map((h) => ({
        hora: h,
        geracao: sel.fonte_geracao_kwh[h],
        bateria: sel.fonte_bateria_kwh[h],
        rede: sel.fonte_rede_kwh[h],
        demanda: dia.data!.demanda_nominal[h],
        consumo: sel.consumo_kw[h],
      }))
    : []

  return (
    <div className="flex flex-col gap-sizes-large">
      <div className="flex flex-wrap items-end gap-sizes-base">
        <label className="flex flex-col gap-sizes-nano text-span-lg">
          Dia
          <Select className="w-96" value={diaAtual ?? ''} onChange={(e) => setEscolhido(Number(e.target.value))}>
            {lista.map((d) => (
              <option key={d.dia} value={d.dia}>
                {d.data} · heur. {reais(d.custos.heuristico)} · RL {reais(d.custos.rl)}
              </option>
            ))}
          </Select>
        </label>
        <label className="flex flex-col gap-sizes-nano text-span-lg">
          Controlador (origem da energia)
          <Select className="w-56" value={controlador} onChange={(e) => setControlador(e.target.value)}>
            {ORDEM.map((c) => (
              <option key={c} value={c}>
                {NOMES_CONTROLADORES[c]}
              </option>
            ))}
          </Select>
        </label>
      </div>
      {dia.isLoading || !dia.data ? (
        <Carregando />
      ) : (
        <div className="grid gap-sizes-large xl:grid-cols-2">
          <Grafico titulo="Custo por hora (R$)">
            <BarChart data={linha('custo_r')}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--ui-outline)" strokeOpacity={0.4} vertical={false} />
              <XAxis dataKey="hora" tick={eixo} />
              <YAxis tick={eixo} width={56} />
              <Tooltip contentStyle={dica} formatter={(v) => reais(Number(v))} labelFormatter={(h) => `${h} h`} />
              <Legend wrapperStyle={{ fontSize: 12 }} />
              {ctrls.map((c) => (
                <Bar key={c} dataKey={c} name={NOMES_CONTROLADORES[c]} fill={COR_CONTROLADOR[c]} isAnimationActive={false} />
              ))}
            </BarChart>
          </Grafico>
          <Grafico titulo="Estado de carga da bateria (%)">
            <LineChart data={linha('soc')}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--ui-outline)" strokeOpacity={0.4} vertical={false} />
              <XAxis dataKey="hora" tick={eixo} />
              <YAxis tick={eixo} width={56} domain={[0, 100]} />
              <Tooltip contentStyle={dica} labelFormatter={(h) => `${h} h`} />
              <Legend wrapperStyle={{ fontSize: 12 }} />
              {ctrls.map((c) => (
                <Line key={c} dataKey={c} name={NOMES_CONTROLADORES[c]} stroke={COR_CONTROLADOR[c]} dot={false} strokeWidth={2} isAnimationActive={false} />
              ))}
            </LineChart>
          </Grafico>
          <Grafico
            titulo={`Origem da energia: ${NOMES_CONTROLADORES[controlador]} (kWh)`}
            descricao="Empilhado: geração própria, bateria e rede. Linha tracejada: demanda nominal das cargas."
          >
            <AreaChart data={energia}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--ui-outline)" strokeOpacity={0.4} vertical={false} />
              <XAxis dataKey="hora" tick={eixo} />
              <YAxis tick={eixo} width={56} />
              <Tooltip contentStyle={dica} labelFormatter={(h) => `${h} h`} />
              <Legend wrapperStyle={{ fontSize: 12 }} />
              <Area dataKey="geracao" name="Geração" stackId="1" stroke="var(--success-success)" fill="var(--success-success)" fillOpacity={0.5} isAnimationActive={false} />
              <Area dataKey="bateria" name="Bateria" stackId="1" stroke="var(--premium-premium)" fill="var(--premium-premium)" fillOpacity={0.5} isAnimationActive={false} />
              <Area dataKey="rede" name="Rede" stackId="1" stroke="var(--error-error)" fill="var(--error-error)" fillOpacity={0.4} isAnimationActive={false} />
              <Line dataKey="demanda" name="Demanda nominal" stroke="var(--surface-on-surface-variant)" strokeDasharray="4 4" dot={false} isAnimationActive={false} />
            </AreaChart>
          </Grafico>
          <Grafico titulo="Geração e consumo (kW)">
            <LineChart data={horas.map((h) => ({ hora: h, geracao: sel?.geracao_kw[h], ...Object.fromEntries(ctrls.map((c) => [c, dia.data!.controladores[c].consumo_kw[h]])) }))}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--ui-outline)" strokeOpacity={0.4} vertical={false} />
              <XAxis dataKey="hora" tick={eixo} />
              <YAxis tick={eixo} width={56} />
              <Tooltip contentStyle={dica} labelFormatter={(h) => `${h} h`} />
              <Legend wrapperStyle={{ fontSize: 12 }} />
              <Line dataKey="geracao" name="Geração" stroke="var(--success-success)" strokeWidth={2.5} dot={false} isAnimationActive={false} />
              {ctrls.map((c) => (
                <Line key={c} dataKey={c} name={`Consumo ${NOMES_CONTROLADORES[c]}`} stroke={COR_CONTROLADOR[c]} dot={false} strokeWidth={1.5} isAnimationActive={false} />
              ))}
            </LineChart>
          </Grafico>
        </div>
      )}
    </div>
  )
}
