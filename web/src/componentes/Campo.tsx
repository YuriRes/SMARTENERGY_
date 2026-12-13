import type { ReactNode } from 'react'

import { Label } from '@/shadcn/ui/label'

/** Rótulo + controle de formulário, empilhados. */
export function Campo({ rotulo, children }: { rotulo: string; children: ReactNode }) {
  return (
    <div className="flex flex-col gap-sizes-nano">
      <Label>{rotulo}</Label>
      {children}
    </div>
  )
}
