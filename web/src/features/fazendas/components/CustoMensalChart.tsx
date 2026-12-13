import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { MESES, formatBRL } from '@/shared/domain'

import type { ResumoMes } from '../types/fazenda'

const axisTick = { fill: 'var(--surface-on-surface-variant)', fontSize: 12 }
const tooltipStyle = {
  background: 'var(--surface-surface-container-highest)',
  border: '1px solid var(--ui-outline)',
  borderRadius: 8,
  color: 'var(--surface-on-surface)',
}

export function CustoMensalChart({ data }: { data: ResumoMes[] }) {
  const rows = data.map((r) => ({
    mes: MESES[r.mes - 1],
    'Fora Ponta': r.custo_fora_ponta_rs,
    Ponta: r.custo_ponta_rs,
  }))
  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={rows} margin={{ top: 8, right: 8, bottom: 0, left: 8 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--ui-outline)" strokeOpacity={0.4} vertical={false} />
        <XAxis dataKey="mes" tick={axisTick} />
        <YAxis tick={axisTick} width={52} />
        <Tooltip formatter={(value) => formatBRL(Number(value))} contentStyle={tooltipStyle} cursor={{ fill: 'var(--surface-surface-dim)' }} />
        <Legend wrapperStyle={{ fontSize: 12 }} />
        <Bar dataKey="Fora Ponta" stackId="c" fill="var(--primary-primary)" />
        <Bar dataKey="Ponta" stackId="c" fill="var(--error-error)" radius={[4, 4, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  )
}
