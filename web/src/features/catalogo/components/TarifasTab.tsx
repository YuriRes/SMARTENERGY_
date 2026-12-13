import { Card, CardContent, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { Spinner } from '@/shadcn/ui/spinner'

import { useTarifas } from '../hooks/useCatalogo'

export function TarifasTab() {
  const { data, isLoading } = useTarifas()
  if (isLoading) return <Spinner />
  if (!data || data.length === 0)
    return <p className="text-span text-surface-on-surface-variant">Nenhuma tarifa cadastrada.</p>

  return (
    <div className="flex flex-col gap-sizes-base">
      {data.map((t) => {
        const horas = [...t.horas].sort((a, b) => a.hora - b.hora)
        return (
          <Card key={t.id}>
            <CardHeader>
              <CardTitle>
                {t.nome} <span className="text-span text-surface-on-surface-variant">({t.moeda})</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-4 gap-sizes-micro sm:grid-cols-6 lg:grid-cols-12">
                {horas.map((h) => {
                  const ponta = h.tipo === 'Ponta'
                  return (
                    <div
                      key={h.hora}
                      className={
                        ponta
                          ? 'flex flex-col items-center rounded-radius-sm bg-error-container p-sizes-micro text-error-on-container'
                          : 'flex flex-col items-center rounded-radius-sm bg-surface-surface-container p-sizes-micro text-surface-on-surface'
                      }
                    >
                      <span className="text-span-micro tabular-nums">
                        {String(h.hora).padStart(2, '0')}h
                      </span>
                      <span className="text-span font-medium tabular-nums">
                        {h.preco_kwh.toFixed(4)}
                      </span>
                    </div>
                  )
                })}
              </div>
            </CardContent>
          </Card>
        )
      })}
    </div>
  )
}
