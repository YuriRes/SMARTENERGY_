export function reais(v: number | null | undefined): string {
  if (v === null || v === undefined) return '—'
  return v.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
}

export function numero(v: number | null | undefined, casas = 2): string {
  if (v === null || v === undefined) return '—'
  return v.toLocaleString('pt-BR', { maximumFractionDigits: casas, minimumFractionDigits: casas })
}

export function dataHora(iso: string | null | undefined): string {
  if (!iso) return '—'
  const d = new Date(iso)
  return Number.isNaN(d.getTime()) ? iso : d.toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' })
}

export function duracao(segundos: number | null | undefined): string {
  if (segundos === null || segundos === undefined) return '—'
  const s = Math.round(segundos)
  if (s < 60) return `${s} s`
  if (s < 3600) return `${Math.floor(s / 60)} min ${s % 60} s`
  return `${Math.floor(s / 3600)} h ${Math.floor((s % 3600) / 60)} min`
}

/** Diferença percentual de `b` em relação a `a` (ex.: RL vs heurístico). */
export function deltaPct(a: number | null | undefined, b: number | null | undefined): string {
  if (a === null || a === undefined || b === null || b === undefined || a === 0) return '—'
  const d = ((b - a) / Math.abs(a)) * 100
  return `${d > 0 ? '+' : ''}${d.toLocaleString('pt-BR', { maximumFractionDigits: 1 })} %`
}

export const NOMES_CONTROLADORES: Record<string, string> = {
  sem_agente: 'Sem agente',
  heuristico: 'Heurístico (regras)',
  rl: 'RL (IQL)',
}
