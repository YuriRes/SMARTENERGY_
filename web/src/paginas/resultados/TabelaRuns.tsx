import { Star, Trash2 } from 'lucide-react'
import { toast } from 'sonner'

import { dataHora, duracao, reais } from '@/componentes/formatos'
import { useApagarRun, useAtualizarRun } from '@/componentes/hooks'
import { ApiError } from '@/infra/api/client'
import type { Modelo } from '@/infra/api/operacao'
import { cn } from '@/shadcn/lib/utils'
import { Badge } from '@/shadcn/ui/badge'
import { Button } from '@/shadcn/ui/button'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'

type Run = Modelo<'ResumoRun'>

export function TabelaRuns({
  runs,
  selecionados,
  alternar,
}: {
  runs: Run[]
  selecionados: string[]
  alternar: (id: string) => void
}) {
  const atualizar = useAtualizarRun()
  const apagar = useApagarRun()

  function erro(e: unknown) {
    toast.error(e instanceof ApiError ? e.message : 'Falha ao salvar')
  }

  function renomear(r: Run) {
    const rotulo = window.prompt(`Rótulo do run ${r.run_id}:`, r.rotulo)
    if (rotulo === null) return
    atualizar.mutate({ run_id: r.run_id, rotulo }, { onError: erro })
  }

  function remover(r: Run) {
    if (!window.confirm(`Apagar o run ${r.run_id} de outputs/runs? Não dá para desfazer.`)) return
    if (selecionados.includes(r.run_id)) alternar(r.run_id)
    apagar.mutate(r.run_id, { onError: erro })
  }

  return (
    <Table>
      <THead>
        <TR>
          <TH className="w-10" />
          <TH>Run</TH>
          <TH>Criado</TH>
          <TH className="text-right">Episódios</TH>
          <TH className="text-right">Duração</TH>
          <TH className="text-right">RL (R$/dia)</TH>
          <TH className="text-right">Heurístico (R$/dia)</TH>
          <TH>Marcas</TH>
          <TH className="text-right">Ações</TH>
        </TR>
      </THead>
      <TBody>
        {runs.map((r) => {
          const marcado = selecionados.includes(r.run_id)
          return (
            <TR key={r.run_id} className={cn(marcado && 'bg-primary-container/40')}>
              <TD>
                <input
                  type="checkbox"
                  className="size-4 cursor-pointer accent-[var(--primary-primary)]"
                  checked={marcado}
                  onChange={() => alternar(r.run_id)}
                  aria-label={`Selecionar ${r.run_id}`}
                />
              </TD>
              <TD>
                <div className="font-medium">{r.rotulo || r.run_id}</div>
                {r.rotulo && <div className="text-span text-surface-on-surface-variant">{r.run_id}</div>}
              </TD>
              <TD>{dataHora(r.criado_em)}</TD>
              <TD className="text-right tabular-nums">{r.n_episodios?.toLocaleString('pt-BR') ?? '—'}</TD>
              <TD className="text-right tabular-nums">{duracao(r.duracao_s)}</TD>
              <TD className="text-right tabular-nums">{reais(r.avaliacao?.rl?.custo_r_dia)}</TD>
              <TD className="text-right tabular-nums">{reais(r.avaliacao?.heuristico?.custo_r_dia)}</TD>
              <TD>
                <div className="flex flex-wrap gap-sizes-nano">
                  {(r.origem === 'arquivado' || r.arquivado) && <Badge variant="premium">arquivado</Badge>}
                  {r.citavel ? <Badge variant="success">citável</Badge> : <Badge variant="neutral">não citável</Badge>}
                  {r.sujo && <Badge variant="warning">código sujo</Badge>}
                  {!r.avaliacao && <Badge variant="neutral">sem avaliação</Badge>}
                </div>
              </TD>
              <TD>
                <div className="flex justify-end gap-sizes-nano">
                  <Button
                    variant="ghost"
                    size="icon"
                    disabled={r.origem !== 'local'}
                    aria-label={r.favorito ? 'Tirar dos favoritos' : 'Favoritar'}
                    onClick={() => atualizar.mutate({ run_id: r.run_id, favorito: !r.favorito }, { onError: erro })}
                  >
                    <Star className={cn('size-4', r.favorito && 'fill-current text-warning-warning')} />
                  </Button>
                  <Button variant="ghost" size="sm" disabled={r.origem !== 'local'} onClick={() => renomear(r)}>
                    Rótulo
                  </Button>
                  <Button
                    variant="ghost"
                    size="icon"
                    disabled={r.origem !== 'local'}
                    aria-label={`Apagar ${r.run_id}`}
                    onClick={() => remover(r)}
                  >
                    <Trash2 className="size-4 text-error-error" />
                  </Button>
                </div>
              </TD>
            </TR>
          )
        })}
      </TBody>
    </Table>
  )
}
