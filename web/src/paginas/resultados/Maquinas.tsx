import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

import { Carregando } from '@/componentes/Aviso'
import { MapaDeCalor } from '@/componentes/MapaDeCalor'
import { SemTrace } from '@/componentes/SemTrace'
import { COR_CONTROLADOR, dica, eixo } from '@/componentes/cores'
import { NOMES_CONTROLADORES, numero } from '@/componentes/formatos'
import { chamar } from '@/infra/api/operacao'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { Select } from '@/shadcn/ui/select'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'

export function Maquinas({ runId }: { runId: string }) {
  const dias = useQuery({ queryKey: ['dias', runId], queryFn: () => chamar('listar_dias_run', { run_id: runId }), retry: false })
  const [escolhida, setEscolhida] = useState<string | null>(null)
  const maquina = escolhida ?? dias.data?.maquinas[0] ?? null
  const dados = useQuery({
    queryKey: ['maquina', runId, maquina],
    queryFn: () => chamar('analisar_maquina', { run_id: runId, maquina: maquina! }),
    enabled: !!maquina,
  })

  if (dias.isLoading) return <Carregando />
  if (dias.isError) return <SemTrace runId={runId} erro={dias.error} />
  const d = dados.data
  const ctrls = d ? Object.keys(d.perfil_consumo) : []
  const perfil = d
    ? d.perfil_demanda.map((v, h) => ({ hora: h, demanda: v, ...Object.fromEntries(ctrls.map((c) => [c, d.perfil_consumo[c][h]])) }))
    : []
  const diario = d
    ? d.datas.map((data, i) => ({ data: data.slice(5), ...Object.fromEntries(ctrls.map((c) => [c, d.consumo_diario[c][i]])) }))
    : []
  const total = (c: string) => (d ? d.consumo_diario[c].reduce((a, b) => a + b, 0) : 0)

  return (
    <div className="flex flex-col gap-sizes-large">
      <label className="flex flex-col gap-sizes-nano text-span-lg">
        Máquina
        <Select className="w-72" value={maquina ?? ''} onChange={(e) => setEscolhida(e.target.value)}>
          {dias.data?.maquinas.map((m) => (
            <option key={m} value={m}>
              {m}
            </option>
          ))}
        </Select>
      </label>
      {!d ? (
        <Carregando />
      ) : (
        <div className="grid gap-sizes-large xl:grid-cols-2">
          <Card className="xl:col-span-2">
            <CardHeader>
              <CardTitle>Demanda nominal (dia × hora, kW)</CardTitle>
              <CardDescription>O que a máquina pediria se ninguém controlasse.</CardDescription>
            </CardHeader>
            <CardContent>
              <MapaDeCalor linhas={d.demanda_nominal} rotulos={d.datas.map((x) => x.slice(5))} unidade="kW" />
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle>Perfil horário médio (kW)</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={260}>
                <LineChart data={perfil}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--ui-outline)" strokeOpacity={0.4} vertical={false} />
                  <XAxis dataKey="hora" tick={eixo} />
                  <YAxis tick={eixo} width={56} />
                  <Tooltip contentStyle={dica} labelFormatter={(h) => `${h} h`} formatter={(v) => numero(Number(v))} />
                  <Legend wrapperStyle={{ fontSize: 12 }} />
                  <Line dataKey="demanda" name="Demanda nominal" stroke="var(--surface-on-surface-variant)" strokeDasharray="4 4" dot={false} isAnimationActive={false} />
                  {ctrls.map((c) => (
                    <Line key={c} dataKey={c} name={NOMES_CONTROLADORES[c] ?? c} stroke={COR_CONTROLADOR[c]} dot={false} strokeWidth={2} isAnimationActive={false} />
                  ))}
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle>Consumo diário (kWh)</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={260}>
                <LineChart data={diario}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--ui-outline)" strokeOpacity={0.4} vertical={false} />
                  <XAxis dataKey="data" tick={eixo} />
                  <YAxis tick={eixo} width={56} />
                  <Tooltip contentStyle={dica} formatter={(v) => numero(Number(v))} />
                  <Legend wrapperStyle={{ fontSize: 12 }} />
                  {ctrls.map((c) => (
                    <Line key={c} dataKey={c} name={NOMES_CONTROLADORES[c] ?? c} stroke={COR_CONTROLADOR[c]} dot={false} strokeWidth={2} isAnimationActive={false} />
                  ))}
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
          <Card className="xl:col-span-2">
            <CardContent className="pt-sizes-large">
              <Table>
                <THead>
                  <TR>
                    <TH>Controlador</TH>
                    <TH className="text-right">kWh no período</TH>
                    <TH className="text-right">kWh / dia</TH>
                  </TR>
                </THead>
                <TBody>
                  {ctrls.map((c) => (
                    <TR key={c}>
                      <TD>{NOMES_CONTROLADORES[c] ?? c}</TD>
                      <TD className="text-right tabular-nums">{numero(total(c), 1)}</TD>
                      <TD className="text-right tabular-nums">{numero(total(c) / Math.max(1, d.datas.length), 1)}</TD>
                    </TR>
                  ))}
                </TBody>
              </Table>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
