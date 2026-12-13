// Uma cor por série; ordem fixa para que o mesmo run tenha a mesma cor em toda a tela.
export const CORES_SERIES = [
  'var(--primary-primary)',
  'var(--success-success)',
  'var(--warning-warning)',
  'var(--premium-premium)',
  'var(--error-error)',
]

// Cor fixa de cada controlador em todos os gráficos.
export const COR_CONTROLADOR: Record<string, string> = {
  sem_agente: 'var(--neutral-neutral)',
  heuristico: 'var(--error-error)',
  rl: 'var(--primary-primary)',
}

// Estilo comum dos eixos e da dica dos gráficos Recharts (tokens do tema).
export const eixo = { fill: 'var(--surface-on-surface-variant)', fontSize: 12 }
export const dica = {
  background: 'var(--surface-surface-container-highest)',
  border: '1px solid var(--ui-outline)',
  borderRadius: 8,
  color: 'var(--surface-on-surface)',
}
