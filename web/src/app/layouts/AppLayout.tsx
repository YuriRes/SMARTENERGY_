import { Outlet } from '@tanstack/react-router'
import { useEffect } from 'react'

import { AppHeader } from '@/components/layout/AppHeader'
import { AppSidebar } from '@/components/layout/AppSidebar'
import { useThemeStore } from '@/infra/stores/useThemeStore'

export function AppLayout() {
  const theme = useThemeStore((s) => s.theme)
  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark')
  }, [theme])

  return (
    <div className="flex min-h-screen bg-ui-background text-surface-on-surface">
      <AppSidebar />
      <div className="flex min-w-0 flex-1 flex-col">
        <AppHeader />
        <main className="flex-1 overflow-x-hidden">
          <div className="mx-auto max-w-[1600px] px-sizes-base py-sizes-large md:px-sizes-giant">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  )
}
