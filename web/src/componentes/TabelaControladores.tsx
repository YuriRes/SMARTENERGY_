import type { Modelo } from '@/infra/api/operacao'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'

import { NOMES_CONTROLADORES, deltaPct, numero, reais } from './formatos'

type Avaliacao = Record<string, Modelo<'ResumoControlador'>>

/** Médias diárias por controlador (avaliacao.json), com o Δ de custo contra o heurístico. */
export function TabelaControladores({ avaliacao }: { avaliacao: Avaliacao }) {
  const base = avaliacao.heuristico?.custo_r_dia
  return (
    <Table>
      <THead>
        <TR>
          <TH>Controlador</TH>
          <TH className="text-right">Custo / dia</TH>
          <TH className="text-right">Δ vs heurístico</TH>
          <TH className="text-right">Rede (kWh/dia)</TH>
          <TH className="text-right">Violações SoC / dia</TH>
          <TH className="text-right">Reward / dia</TH>
        </TR>
      </THead>
      <TBody>
        {Object.entries(avaliacao).map(([nome, c]) => (
          <TR key={nome}>
            <TD className="font-medium">{NOMES_CONTROLADORES[nome] ?? nome}</TD>
            <TD className="text-right tabular-nums">{reais(c.custo_r_dia)}</TD>
            <TD className="text-right tabular-nums">{nome === 'heuristico' ? '—' : deltaPct(base, c.custo_r_dia)}</TD>
            <TD className="text-right tabular-nums">{numero(c.rede_kwh_dia)}</TD>
            <TD className="text-right tabular-nums">{numero(c.violacoes_soc_dia)}</TD>
            <TD className="text-right tabular-nums">{numero(c.reward_dia, 1)}</TD>
          </TR>
        ))}
      </TBody>
    </Table>
  )
}
