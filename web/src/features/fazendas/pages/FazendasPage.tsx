import { Link } from '@tanstack/react-router'
import { ArrowRight, Trash2 } from 'lucide-react'
import { toast } from 'sonner'

import { ApiError } from '@/infra/api/client'
import { Badge } from '@/shadcn/ui/badge'
import { Button } from '@/shadcn/ui/button'
import { Spinner } from '@/shadcn/ui/spinner'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'

import { CriarFazendaDialog } from '../components/CriarFazendaDialog'
import { useDeleteFazenda, useFazendas } from '../hooks/useFazendas'

const PORTE_VARIANT = {
  Pequena: 'success',
  Média: 'primary',
  Grande: 'premium',
} as const

export function FazendasPage() {
  const { data, isLoading, isError, error } = useFazendas()
  const del = useDeleteFazenda()

  function handleDelete(id: string) {
    if (!window.confirm(`Excluir a fazenda ${id}?`)) return
    del.mutate(id, {
      onSuccess: () => toast.success(`Fazenda ${id} excluída`),
      onError: (e) => toast.error(e instanceof ApiError ? e.message : 'Falha ao excluir'),
    })
  }

  return (
    <div className="flex flex-col gap-sizes-large">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-h3 font-medium text-surface-on-surface">Dados e fazendas</h2>
          <p className="text-span text-surface-on-surface-variant">
            Fazendas do FEMS (gerador de dados). FAZ-001 e FAZ-002 são as de referência; as novas
            ficam em configs/fazendas/ e viram fonte de dados para treino.
          </p>
        </div>
        <div className="flex gap-sizes-micro">
          <Link to="/catalogo">
            <Button variant="outline">Catálogo</Button>
          </Link>
          <CriarFazendaDialog />
        </div>
      </div>

      {isLoading ? (
        <div className="flex items-center gap-sizes-micro text-surface-on-surface-variant">
          <Spinner /> Carregando…
        </div>
      ) : isError ? (
        <div className="rounded-radius-md border border-error-error/40 bg-error-container/40 p-sizes-large text-error-on-container">
          Não foi possível carregar as fazendas ({error instanceof ApiError ? error.message : 'API indisponível'}).
          Confira se o servidor está no ar (<code>python -m smarty_energy.api</code>).
        </div>
      ) : !data || data.length === 0 ? (
        <div className="rounded-radius-lg border border-ui-outline/60 bg-surface-surface-container p-sizes-giant text-center text-surface-on-surface-variant">
          Nenhuma fazenda cadastrada. Crie a primeira com <strong>Nova fazenda</strong>.
        </div>
      ) : (
        <Table>
          <THead>
            <TR>
              <TH>ID</TH>
              <TH>Nome</TH>
              <TH>Porte</TH>
              <TH className="text-right">Tamanho</TH>
              <TH className="text-right">Cargas ativas</TH>
              <TH className="text-right">Ações</TH>
            </TR>
          </THead>
          <TBody>
            {data.map((f) => {
              const ativas = f.cargas.filter((c) => c.status === 'Ativo').length
              return (
                <TR key={f.id}>
                  <TD className="font-medium">
                    {f.id} {f.referencia ? <Badge variant="neutral">referência</Badge> : null}
                  </TD>
                  <TD>{f.nome}</TD>
                  <TD>
                    <Badge variant={PORTE_VARIANT[f.tipo]}>{f.tipo}</Badge>
                  </TD>
                  <TD className="text-right tabular-nums">{f.tamanho_ha} ha</TD>
                  <TD className="text-right tabular-nums">{ativas}</TD>
                  <TD>
                    <div className="flex justify-end gap-sizes-micro">
                      <Link to="/fazendas/$id" params={{ id: f.id }}>
                        <Button variant="ghost" size="sm">
                          Abrir <ArrowRight className="size-4" />
                        </Button>
                      </Link>
                      {f.referencia ? null : (
                        <Button
                          variant="ghost"
                          size="icon"
                          aria-label={`Excluir ${f.id}`}
                          onClick={() => handleDelete(f.id)}
                        >
                          <Trash2 className="size-4 text-error-error" />
                        </Button>
                      )}
                    </div>
                  </TD>
                </TR>
              )
            })}
          </TBody>
        </Table>
      )}
    </div>
  )
}
