import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import type { Modelo } from '@/infra/api/operacao'

import { CORES_SERIES } from './cores'

const eixo = { fill: 'var(--surface-on-surface-variant)', fontSize: 12 }
const dica = {
  background: 'var(--surface-surface-container-highest)',
  border: '1px solid var(--ui-outline)',
  borderRadius: 8,
  color: 'var(--surface-on-surface)',
}

type Curva = Modelo<'CurvaDeAprendizado'>
type Metrica = 'custo' | 'reward' | 'epsilon'

/**
 * Curva de aprendizado de um ou mais runs, sobre o eixo de episódios.
 * Cada ponto é a média de um bloco de episódios (o servidor reduz a ~600 pontos).
 */
export function GraficoCurvas({
  series,
  metrica,
  altura = 300,
}: {
  series: { nome: string; curva: Curva }[]
  metrica: Metrica
  altura?: number
}) {
  // Junta as séries por número de episódio (runs com tamanhos diferentes ficam alinhados).
  const porEpisodio = new Map<number, Record<string, number>>()
  for (const { nome, curva } of series) {
    const valores = curva[metrica]
    if (!valores) continue
    curva.episodio.forEach((ep, i) => {
      const linha = porEpisodio.get(ep) ?? { episodio: ep }
      linha[nome] = valores[i]
      porEpisodio.set(ep, linha)
    })
  }
  const linhas = [...porEpisodio.values()].sort((a, b) => a.episodio - b.episodio)

  return (
    <ResponsiveContainer width="100%" height={altura}>
      <LineChart data={linhas} margin={{ top: 8, right: 8, bottom: 0, left: 8 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--ui-outline)" strokeOpacity={0.4} vertical={false} />
        <XAxis dataKey="episodio" type="number" domain={['dataMin', 'dataMax']} tick={eixo} />
        <YAxis tick={eixo} width={72} domain={['auto', 'auto']} />
        <Tooltip
          contentStyle={dica}
          labelFormatter={(ep) => `Episódio ${ep}`}
          formatter={(v) => Number(v).toLocaleString('pt-BR', { maximumFractionDigits: 2 })}
        />
        {series.length > 1 && <Legend wrapperStyle={{ fontSize: 12 }} />}
        {series.map(({ nome }, i) => (
          <Line
            key={nome}
            type="monotone"
            dataKey={nome}
            stroke={CORES_SERIES[i % CORES_SERIES.length]}
            strokeWidth={2}
            dot={false}
            connectNulls
            isAnimationActive={false}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  )
}
