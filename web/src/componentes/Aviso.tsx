import type { ReactNode } from 'react'

import { ApiError } from '@/infra/api/client'
import { Spinner } from '@/shadcn/ui/spinner'

export function Carregando() {
  return (
    <div className="flex items-center gap-sizes-micro text-surface-on-surface-variant">
      <Spinner /> Carregando…
    </div>
  )
}

export function ErroApi({ erro }: { erro: unknown }) {
  return (
    <div className="rounded-radius-md border border-error-error/40 bg-error-container/40 p-sizes-large text-error-on-container">
      Não foi possível falar com a API ({erro instanceof ApiError ? erro.message : 'servidor fora do ar'}). Confira
      se o servidor está rodando: <code>python -m smarty_energy.api</code>.
    </div>
  )
}

export function Vazio({ children }: { children: ReactNode }) {
  return (
    <div className="rounded-radius-lg border border-ui-outline/60 bg-surface-surface-container p-sizes-giant text-center text-surface-on-surface-variant">
      {children}
    </div>
  )
}
