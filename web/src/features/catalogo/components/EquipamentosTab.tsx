import { Spinner } from '@/shadcn/ui/spinner'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'
import { AREA_LABEL } from '@/shared/domain'

import { useEquipamentos } from '../hooks/useCatalogo'

export function EquipamentosTab() {
  const { data, isLoading } = useEquipamentos()

  return (
    <div className="flex flex-col gap-sizes-base">
      {isLoading ? (
        <Spinner />
      ) : (
        <Table>
          <THead>
            <TR>
              <TH>ID</TH>
              <TH>Área</TH>
              <TH>Equipamento</TH>
              <TH className="text-right">Potência (kW)</TH>
              <TH className="text-right">Peq/Méd/Grd</TH>
              <TH>Perfil (24 h)</TH>
            </TR>
          </THead>
          <TBody>
            {(data ?? []).map((e) => (
              <TR key={e.id}>
                <TD className="font-medium">{e.id}</TD>
                <TD>{AREA_LABEL[e.area]}</TD>
                <TD>{e.equipamento}</TD>
                <TD className="text-right tabular-nums">{e.potencia_kw}</TD>
                <TD className="text-right tabular-nums">
                  {e.qtd_peq}/{e.qtd_med}/{e.qtd_grande}
                </TD>
                <TD>
                  <PerfilMini perfil={e.perfil_horario} />
                </TD>
              </TR>
            ))}
          </TBody>
        </Table>
      )}
    </div>
  )
}

/** 24 barrinhas com o fator de uso de cada hora (0 a 1). */
function PerfilMini({ perfil }: { perfil: number[] }) {
  return (
    <div className="flex h-5 items-end gap-px" title={perfil.map((v, h) => `${h}h: ${v}`).join('\n')}>
      {perfil.map((v, h) => (
        <span key={h} className="w-1 bg-primary-primary" style={{ height: `${Math.max(v * 100, 4)}%`, opacity: v ? 1 : 0.2 }} />
      ))}
    </div>
  )
}
