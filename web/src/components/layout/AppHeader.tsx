import { Moon, Sun } from 'lucide-react'

import { useThemeStore } from '@/infra/stores/useThemeStore'
import { Button } from '@/shadcn/ui/button'

export function AppHeader() {
  const theme = useThemeStore((s) => s.theme)
  const toggle = useThemeStore((s) => s.toggle)
  return (
    <header className="flex items-center justify-between border-b border-ui-outline/60 bg-surface-surface px-sizes-large py-sizes-base">
      <div>
        <h1 className="text-h5 font-medium text-surface-on-surface">Bancada SmartEnergy</h1>
        <p className="text-span text-surface-on-surface-variant">Runs, jobs e resultados · API local em /api, MCP em /mcp</p>
      </div>
      <Button variant="ghost" size="icon" onClick={toggle} aria-label="Alternar tema claro/escuro">
        {theme === 'light' ? <Moon className="size-5" /> : <Sun className="size-5" />}
      </Button>
    </header>
  )
}
