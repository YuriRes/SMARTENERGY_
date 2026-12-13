import { createContext, useContext, useState, type ReactNode } from 'react'

import { cn } from '@/shadcn/lib/utils'

type TabsCtx = { value: string; setValue: (v: string) => void }
const Ctx = createContext<TabsCtx | null>(null)

function useTabs(): TabsCtx {
  const ctx = useContext(Ctx)
  if (!ctx) throw new Error('Tabs.* deve ser usado dentro de <Tabs>')
  return ctx
}

export function Tabs({
  defaultValue,
  className,
  children,
}: {
  defaultValue: string
  className?: string
  children: ReactNode
}) {
  const [value, setValue] = useState(defaultValue)
  return (
    <Ctx.Provider value={{ value, setValue }}>
      <div className={className}>{children}</div>
    </Ctx.Provider>
  )
}

export function TabsList({ className, children }: { className?: string; children: ReactNode }) {
  return (
    <div
      role="tablist"
      className={cn(
        'inline-flex gap-sizes-nano rounded-radius-md bg-surface-surface-container p-sizes-nano',
        className,
      )}
    >
      {children}
    </div>
  )
}

export function TabsTrigger({ value, children }: { value: string; children: ReactNode }) {
  const ctx = useTabs()
  const active = ctx.value === value
  return (
    <button
      type="button"
      role="tab"
      aria-selected={active}
      onClick={() => ctx.setValue(value)}
      className={cn(
        'cursor-pointer rounded-radius-sm px-sizes-base py-sizes-micro text-span-lg font-medium transition-all duration-200',
        active
          ? 'bg-surface-surface-container-highest text-primary-primary shadow-level-1'
          : 'text-surface-on-surface-variant hover:text-surface-on-surface',
      )}
    >
      {children}
    </button>
  )
}

export function TabsContent({ value, children }: { value: string; children: ReactNode }) {
  const ctx = useTabs()
  if (ctx.value !== value) return null
  return <div role="tabpanel" className="pt-sizes-large">{children}</div>
}
