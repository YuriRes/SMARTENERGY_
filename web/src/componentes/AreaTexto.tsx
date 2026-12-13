import { type TextareaHTMLAttributes } from 'react'

import { cn } from '@/shadcn/lib/utils'

/** Caixa de texto de várias linhas no mesmo estilo do Input. */
export function AreaTexto({ className, ...props }: TextareaHTMLAttributes<HTMLTextAreaElement>) {
  return (
    <textarea
      className={cn(
        'min-h-24 w-full rounded-radius-md border border-ui-outline bg-surface-surface-container-lowest p-sizes-base text-span-lg text-surface-on-surface',
        'transition-all duration-200 hover:border-primary-primary placeholder:text-surface-on-surface-variant/60',
        'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary-primary disabled:opacity-50',
        className,
      )}
      {...props}
    />
  )
}
