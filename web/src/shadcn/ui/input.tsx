import { type InputHTMLAttributes, forwardRef } from 'react'

import { cn } from '@/shadcn/lib/utils'

export const Input = forwardRef<HTMLInputElement, InputHTMLAttributes<HTMLInputElement>>(
  ({ className, ...props }, ref) => (
    <input
      ref={ref}
      className={cn(
        'h-sizes-giant w-full rounded-radius-md border border-ui-outline bg-surface-surface-container-lowest px-sizes-base text-span-lg text-surface-on-surface',
        'transition-all duration-200 hover:border-primary-primary placeholder:text-surface-on-surface-variant/60',
        'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary-primary disabled:opacity-50',
        'aria-[invalid=true]:border-error-error',
        className,
      )}
      {...props}
    />
  ),
)
Input.displayName = 'Input'
