import { cva, type VariantProps } from 'class-variance-authority'
import { type HTMLAttributes } from 'react'

import { cn } from '@/shadcn/lib/utils'

const badgeVariants = cva(
  'inline-flex items-center gap-sizes-nano rounded-radius-full px-sizes-mini py-sizes-nano text-span-micro font-medium',
  {
    variants: {
      variant: {
        neutral: 'bg-neutral-container text-neutral-on-neutral-container',
        success: 'bg-success-container text-success-on-container',
        error: 'bg-error-container text-error-on-container',
        warning: 'bg-warning-container text-warning-on-container',
        primary: 'bg-primary-container text-primary-on-container',
        premium: 'bg-premium-container text-premium-on-container',
      },
    },
    defaultVariants: { variant: 'neutral' },
  },
)

export type BadgeProps = HTMLAttributes<HTMLSpanElement> & VariantProps<typeof badgeVariants>

export function Badge({ className, variant, ...props }: BadgeProps) {
  return <span className={cn(badgeVariants({ variant }), className)} {...props} />
}
