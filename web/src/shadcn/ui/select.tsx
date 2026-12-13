import { type SelectHTMLAttributes, forwardRef } from 'react'

import { cn } from '@/shadcn/lib/utils'

// Select nativo estilizado com tokens (acessível, sem dependência extra).
export const Select = forwardRef<HTMLSelectElement, SelectHTMLAttributes<HTMLSelectElement>>(
  ({ className, children, ...props }, ref) => (
    <select
      ref={ref}
      className={cn(
        'h-sizes-giant w-full rounded-radius-md border border-ui-outline bg-surface-surface-container-lowest px-sizes-base text-span-lg text-surface-on-surface',
        'transition-all duration-200 hover:border-primary-primary',
        'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary-primary disabled:opacity-50',
        className,
      )}
      {...props}
    >
      {children}
    </select>
  ),
)
Select.displayName = 'Select'
