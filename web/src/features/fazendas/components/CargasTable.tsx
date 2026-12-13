import { Badge } from '@/shadcn/ui/badge'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'

import type { FazendaCarga } from '../types/fazenda'

export function CargasTable({ cargas }: { cargas: FazendaCarga[] }) {
  return (
    <Table>
      <THead>
        <TR>
          <TH>Carga</TH>
          <TH>Tipo</TH>
          <TH className="text-right">Cons. Máx (kW)</TH>
          <TH className="text-right">Cons. Mín (kW)</TH>
          <TH>Status</TH>
        </TR>
      </THead>
      <TBody>
        {cargas.map((c) => (
          <TR key={c.carga}>
            <TD className="font-medium">{c.carga}</TD>
            <TD>
              <Badge variant={c.tipo === 'Armazenamento' ? 'premium' : c.tipo === 'Agrícola' ? 'warning' : 'neutral'}>
                {c.tipo}
              </Badge>
            </TD>
            <TD className="text-right tabular-nums">{c.cons_max_kw.toFixed(3)}</TD>
            <TD className="text-right tabular-nums">{c.cons_min_kw.toFixed(3)}</TD>
            <TD>
              <Badge variant={c.status === 'Ativo' ? 'success' : 'neutral'}>{c.status}</Badge>
            </TD>
          </TR>
        ))}
      </TBody>
    </Table>
  )
}
