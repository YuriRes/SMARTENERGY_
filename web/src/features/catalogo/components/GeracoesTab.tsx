import { Badge } from '@/shadcn/ui/badge'
import { Spinner } from '@/shadcn/ui/spinner'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'
import { TIPO_GERACAO_LABEL } from '@/shared/domain'

import { useGeracoes } from '../hooks/useCatalogo'

export function GeracoesTab() {
  const { data, isLoading } = useGeracoes()

  return (
    <div className="flex flex-col gap-sizes-base">
      {isLoading ? (
        <Spinner />
      ) : (
        <Table>
          <THead>
            <TR>
              <TH>ID</TH>
              <TH>Tipo</TH>
              <TH className="text-right">kWp</TH>
              <TH className="text-right">Efic. %</TH>
              <TH className="text-right">Ref.</TH>
              <TH className="text-right">Máx/Mín</TH>
            </TR>
          </THead>
          <TBody>
            {(data ?? []).map((g) => (
              <TR key={g.id}>
                <TD className="font-medium">{g.id}</TD>
                <TD>
                  <Badge variant={g.tipo === 'solar_fv' ? 'warning' : 'primary'}>
                    {TIPO_GERACAO_LABEL[g.tipo]}
                  </Badge>
                </TD>
                <TD className="text-right tabular-nums">{g.pot_nominal_kwp}</TD>
                <TD className="text-right tabular-nums">{g.eficiencia_pct}</TD>
                <TD className="text-right tabular-nums">{g.ref_conversao}</TD>
                <TD className="text-right tabular-nums">
                  {g.gen_max_kw}/{g.gen_min_kw}
                </TD>
              </TR>
            ))}
          </TBody>
        </Table>
      )}
    </div>
  )
}
