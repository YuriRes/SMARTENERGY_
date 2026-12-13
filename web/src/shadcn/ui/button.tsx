import { cva, type VariantProps } from 'class-variance-authority'
import { type ButtonHTMLAttributes, forwardRef } from 'react'

import { cn } from '@/shadcn/lib/utils'

const buttonVariants = cva(
  'inline-flex items-center justify-center gap-sizes-micro rounded-radius-md text-span-lg font-medium transition-all duration-200 hover:scale-[1.02] active:scale-95 disabled:pointer-events-none disabled:opacity-50 cursor-pointer',
  {
    variants: {
      variant: {
        primary: 'bg-primary-primary text-primary-on-primary hover:bg-primary-primary/90',
        secondary:
          'bg-neutral-container text-neutral-on-neutral-container border border-ui-outline/20 hover:bg-neutral-container/80',
        ghost: 'bg-transparent text-surface-on-surface hover:bg-surface-surface-dim',
        destructive: 'bg-error-error text-error-on-error hover:bg-error-error/90',
        outline:
          'border border-ui-outline bg-transparent text-surface-on-surface hover:bg-surface-surface-dim',
      },
      size: {
        sm: 'h-sizes-huge px-sizes-mini text-span',
        md: 'h-sizes-giant px-sizes-base',
        icon: 'h-sizes-giant w-sizes-giant',
      },
    },
    defaultVariants: { variant: 'primary', size: 'md' },
  },
)

export type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> &
  VariantProps<typeof buttonVariants>

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, ...props }, ref) => (
    <button ref={ref} className={cn(buttonVariants({ variant, size }), className)} {...props} />
  ),
)
Button.displayName = 'Button'
