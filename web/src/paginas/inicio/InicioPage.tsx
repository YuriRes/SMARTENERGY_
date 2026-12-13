import { Link } from '@tanstack/react-router'
import { ArrowRight } from 'lucide-react'

import { Carregando, ErroApi } from '@/componentes/Aviso'
import { EstadoJob } from '@/componentes/EstadoJob'
import { dataHora, reais } from '@/componentes/formatos'
import { useJobs, useRuns } from '@/componentes/hooks'
import { Button } from '@/shadcn/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'

export function InicioPage() {
  const runs = useRuns()
  const jobs = useJobs()
  if (runs.isLoading || jobs.isLoading) return <Carregando />
  if (runs.isError) return <ErroApi erro={runs.error} />

  const ativos = (jobs.data?.jobs ?? []).filter((j) => j.estado === 'rodando' || j.estado === 'na_fila')
  const ultimos = (runs.data?.runs ?? []).slice(0, 5)

  return (
    <div className="flex flex-col gap-sizes-large">
      <div>
        <h2 className="text-h3 font-medium text-surface-on-surface">Início</h2>
        <p className="text-span text-surface-on-surface-variant">
          O que está rodando agora e os runs mais recentes desta máquina.
        </p>
      </div>
      <div className="grid gap-sizes-large lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Jobs ativos</CardTitle>
            <CardDescription>{ativos.length === 0 ? 'Nenhum job rodando ou na fila.' : `${ativos.length} job(s)`}</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-sizes-micro">
            {ativos.map((j) => (
              <div key={j.job_id} className="flex items-center justify-between gap-sizes-micro">
                <span className="text-span-lg">
                  {j.tipo} · <span className="text-surface-on-surface-variant">{j.job_id}</span>
                </span>
                <EstadoJob estado={j.estado} />
              </div>
            ))}
            <Link to="/jobs" className="self-start">
              <Button variant="outline" size="sm">
                Abrir Jobs <ArrowRight className="size-4" />
              </Button>
            </Link>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Últimos runs</CardTitle>
            <CardDescription>{runs.data?.runs.length ?? 0} run(s) no total</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-sizes-micro">
            {ultimos.map((r) => (
              <div key={r.run_id} className="flex items-center justify-between gap-sizes-micro text-span-lg">
                <span>
                  {r.favorito ? '★ ' : ''}
                  {r.rotulo || r.run_id}
                  <span className="text-surface-on-surface-variant"> · {dataHora(r.criado_em)}</span>
                </span>
                <span className="tabular-nums">{reais(r.avaliacao?.rl?.custo_r_dia)}</span>
              </div>
            ))}
            <Link to="/resultados" className="self-start">
              <Button variant="outline" size="sm">
                Abrir Resultados <ArrowRight className="size-4" />
              </Button>
            </Link>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
