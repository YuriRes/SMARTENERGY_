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

import { MESES, formatKwh } from '@/shared/domain'

import type { ResumoMes } from '../types/fazenda'

const axisTick = { fill: 'var(--surface-on-surface-variant)', fontSize: 12 }
const tooltipStyle = {
  background: 'var(--surface-surface-container-highest)',
  border: '1px solid var(--ui-outline)',
  borderRadius: 8,
  color: 'var(--surface-on-surface)',
}

export function ConsumoGeracaoChart({ data }: { data: ResumoMes[] }) {
  const rows = data.map((r) => ({
    mes: MESES[r.mes - 1],
    Consumo: r.consumo_kwh,
    Geração: r.geracao_kwh,
  }))
  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={rows} margin={{ top: 8, right: 8, bottom: 0, left: 8 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--ui-outline)" strokeOpacity={0.4} vertical={false} />
        <XAxis dataKey="mes" tick={axisTick} />
        <YAxis tick={axisTick} width={64} tickFormatter={(v) => formatKwh(Number(v))} />
        <Tooltip formatter={(value) => `${formatKwh(Number(value))} kWh`} contentStyle={tooltipStyle} />
        <Legend wrapperStyle={{ fontSize: 12 }} />
        <Line type="monotone" dataKey="Consumo" stroke="var(--primary-primary)" strokeWidth={2.5} dot={false} />
        <Line type="monotone" dataKey="Geração" stroke="var(--success-success)" strokeWidth={2.5} dot={false} />
      </LineChart>
    </ResponsiveContainer>
  )
}
