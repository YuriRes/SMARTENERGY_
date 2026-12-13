import { type HTMLAttributes } from 'react'

import { cn } from '@/shadcn/lib/utils'

type DivProps = HTMLAttributes<HTMLDivElement>

export function Card({ className, ...props }: DivProps) {
  return (
    <div
      className={cn(
        'bg-surface-surface-container-highest rounded-radius-lg border border-ui-outline/70 shadow-level-2',
        className,
      )}
      {...props}
    />
  )
}

export function CardHeader({ className, ...props }: DivProps) {
  return <div className={cn('flex flex-col gap-sizes-nano p-sizes-large pb-sizes-micro', className)} {...props} />
}

export function CardTitle({ className, ...props }: HTMLAttributes<HTMLHeadingElement>) {
  return <h3 className={cn('text-h5 font-medium text-surface-on-surface', className)} {...props} />
}

export function CardDescription({ className, ...props }: HTMLAttributes<HTMLParagraphElement>) {
  return <p className={cn('text-span text-surface-on-surface-variant', className)} {...props} />
}

export function CardContent({ className, ...props }: DivProps) {
  return <div className={cn('p-sizes-large pt-sizes-micro', className)} {...props} />
}
