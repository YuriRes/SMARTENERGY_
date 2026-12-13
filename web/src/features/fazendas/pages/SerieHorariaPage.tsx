import { Link, useParams } from '@tanstack/react-router'
import { useVirtualizer } from '@tanstack/react-virtual'
import { ArrowLeft } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'

import { Badge } from '@/shadcn/ui/badge'
import { Button } from '@/shadcn/ui/button'
import { Select } from '@/shadcn/ui/select'
import { Spinner } from '@/shadcn/ui/spinner'
import { MESES, formatBRL } from '@/shared/domain'

import { useSimulacao } from '../hooks/useFazendas'

const COLS = 'grid grid-cols-[8rem_1fr_1fr_1fr_7rem] items-center gap-sizes-base px-sizes-base'

function rotuloHora(dataHora: string): string {
  const [d, t] = dataHora.split('T')
  const [, m, dia] = d.split('-')
  return `${dia}/${m} ${t.slice(0, 2)}h`
}

export function SerieHorariaPage() {
  const { id } = useParams({ from: '/fazendas/$id/serie' })
  const [mes, setMes] = useState(1)
  const { data, isLoading, isError } = useSimulacao(id, true)

  const rows = useMemo(() => (data ?? []).filter((r) => r.mes === mes), [data, mes])
  const parentRef = useRef<HTMLDivElement>(null)
  const virt = useVirtualizer({
    count: rows.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => 40,
    overscan: 12,
  })

  return (
    <div className="flex flex-col gap-sizes-large">
      <div className="flex flex-wrap items-center justify-between gap-sizes-base">
        <div className="flex items-center gap-sizes-base">
          <Link to="/fazendas/$id" params={{ id }}>
            <Button variant="ghost" size="icon" aria-label="Voltar">
              <ArrowLeft className="size-5" />
            </Button>
          </Link>
          <div>
            <h2 className="text-h3 font-medium text-surface-on-surface">Série horária</h2>
            <p className="text-span text-surface-on-surface-variant">
              {id} · fatura de 8.760 h (filtrada por mês)
            </p>
          </div>
        </div>
        <label className="flex items-center gap-sizes-micro text-span-lg text-surface-on-surface">
          Mês
          <Select className="w-40" value={mes} onChange={(e) => setMes(Number(e.target.value))}>
            {MESES.map((label, i) => (
              <option key={label} value={i + 1}>
                {label}
              </option>
            ))}
          </Select>
        </label>
      </div>

      {isLoading ? (
        <div className="flex items-center gap-sizes-micro text-surface-on-surface-variant">
          <Spinner /> Recomputando a série (8.760 h)…
        </div>
      ) : isError ? (
        <p className="text-span text-error-error">Falha ao carregar a série (backend no ar?).</p>
      ) : (
        <div className="rounded-radius-md border border-ui-outline/60">
          <div
            className={`${COLS} border-b border-ui-outline/60 bg-surface-surface-container py-sizes-mini text-span font-medium text-surface-on-surface-variant`}
          >
            <span>Data/Hora</span>
            <span className="text-right">Consumo (kWh)</span>
            <span className="text-right">Geração (kWh)</span>
            <span className="text-right">Custo</span>
            <span className="text-right">Horário</span>
          </div>
          <div ref={parentRef} className="h-[600px] overflow-auto">
            <div style={{ height: virt.getTotalSize(), position: 'relative', width: '100%' }}>
              {virt.getVirtualItems().map((vi) => {
                const r = rows[vi.index]
                return (
                  <div
                    key={vi.key}
                    className={`${COLS} border-b border-ui-outline/30 text-span-lg text-surface-on-surface`}
                    style={{
                      position: 'absolute',
                      top: 0,
                      left: 0,
                      width: '100%',
                      height: vi.size,
                      transform: `translateY(${vi.start}px)`,
                    }}
                  >
                    <span className="tabular-nums">{rotuloHora(r.data_hora)}</span>
                    <span className="text-right tabular-nums">{r.consumo_kwh.toFixed(3)}</span>
                    <span className="text-right tabular-nums">{r.geracao_kwh.toFixed(3)}</span>
                    <span className="text-right tabular-nums">{formatBRL(r.custo_rs)}</span>
                    <span className="flex justify-end">
                      <Badge variant={r.tipo_horario === 'Ponta' ? 'error' : 'neutral'}>
                        {r.tipo_horario}
                      </Badge>
                    </span>
                  </div>
                )
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
