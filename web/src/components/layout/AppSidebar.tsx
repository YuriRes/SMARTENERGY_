import { Link } from '@tanstack/react-router'
import { Zap } from 'lucide-react'

import { PAGINAS } from '@/paginas/registro'

export function AppSidebar() {
  return (
    <aside className="flex w-60 shrink-0 flex-col border-r border-ui-outline/60 bg-surface-surface-container p-sizes-base">
      <div className="mb-sizes-large flex items-center gap-sizes-micro px-sizes-micro">
        <Zap className="size-6 text-primary-primary" />
        <span className="text-h5 font-medium text-surface-on-surface">SmartEnergy</span>
      </div>
      <nav className="flex flex-col gap-sizes-nano">
        {PAGINAS.map(({ rota, nome, icone: Icon }) => (
          <Link
            key={rota}
            to={rota}
            activeOptions={{ exact: rota === '/' }}
            className="flex items-center gap-sizes-micro rounded-radius-md px-sizes-base py-sizes-micro text-span-lg text-surface-on-surface-variant transition-all duration-200 hover:bg-surface-surface-dim hover:text-surface-on-surface"
            activeProps={{ className: 'bg-primary-container text-primary-on-container hover:bg-primary-container' }}
          >
            <Icon className="size-5" />
            {nome}
          </Link>
        ))}
      </nav>
    </aside>
  )
}
