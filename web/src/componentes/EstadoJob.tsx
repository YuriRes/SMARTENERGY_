import type { Modelo } from '@/infra/api/operacao'
import { Badge, type BadgeProps } from '@/shadcn/ui/badge'

type Estado = Modelo<'Job'>['estado']

const VARIANTE: Record<Estado, BadgeProps['variant']> = {
  na_fila: 'neutral',
  rodando: 'primary',
  concluido: 'success',
  falhou: 'error',
  cancelado: 'warning',
  interrompido: 'warning',
}

const NOME: Record<Estado, string> = {
  na_fila: 'na fila',
  rodando: 'rodando',
  concluido: 'concluído',
  falhou: 'falhou',
  cancelado: 'cancelado',
  interrompido: 'interrompido',
}

export function EstadoJob({ estado }: { estado: Estado }) {
  return <Badge variant={VARIANTE[estado]}>{NOME[estado]}</Badge>
}
