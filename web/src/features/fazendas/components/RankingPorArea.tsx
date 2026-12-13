import { Card, CardContent, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { AREA_LABEL, formatBRL, formatKwh, type Area } from '@/shared/domain'

import type { Ranking } from '../types/fazenda'

const ORDEM: Area[] = ['irrigacao', 'escritorio', 'cozinha', 'quarto']

export function RankingPorArea({ ranking }: { ranking: Ranking }) {
  return (
    <div className="grid grid-cols-1 gap-sizes-base md:grid-cols-2">
      {ORDEM.filter((a) => ranking.por_area[a]?.length).map((area) => {
        const itens = ranking.por_area[area]
        const max = Math.max(1, ...itens.map((i) => i.kwh_ano))
        return (
          <Card key={area}>
            <CardHeader>
              <CardTitle>{AREA_LABEL[area]}</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-sizes-mini">
              {itens.map((item) => (
                <div key={item.equipamento_id} className="flex flex-col gap-sizes-nano">
                  <div className="flex items-baseline justify-between text-span-lg text-surface-on-surface">
                    <span>{item.equipamento}</span>
                    <span className="tabular-nums">{formatKwh(item.kwh_ano)} kWh</span>
                  </div>
                  <div className="h-sizes-micro overflow-hidden rounded-radius-full bg-surface-surface-dim">
                    <div
                      className="h-full rounded-radius-full bg-primary-primary"
                      style={{ width: `${(item.kwh_ano / max) * 100}%` }}
                    />
                  </div>
                  <div className="flex justify-between text-span-micro text-surface-on-surface-variant">
                    <span className="tabular-nums">{item.pct_area.toFixed(1)}% da área</span>
                    <span className="tabular-nums">{formatBRL(item.custo_ano)}/ano</span>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        )
      })}
    </div>
  )
}
