import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { toast } from 'sonner'

import { Carregando, ErroApi, Vazio } from '@/componentes/Aviso'
import { dataHora } from '@/componentes/formatos'
import { ApiError } from '@/infra/api/client'
import { chamar, type Modelo } from '@/infra/api/operacao'
import { cn } from '@/shadcn/lib/utils'
import { Badge, type BadgeProps } from '@/shadcn/ui/badge'
import { Button } from '@/shadcn/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'

type Proposta = Modelo<'Proposta'>

const VARIANTE: Record<Proposta['estado'], BadgeProps['variant']> = {
  pendente: 'warning',
  aprovada: 'success',
  rejeitada: 'neutral',
}

/** Mudanças sugeridas (pela LLM revisora ou por um agente via MCP): aprovar ou rejeitar. */
export function PropostasPage() {
  const props = useQuery({ queryKey: ['propostas'], queryFn: () => chamar('listar_propostas'), refetchInterval: 5_000 })
  const [selecionada, setSelecionada] = useState<string | null>(null)
  const lista = props.data?.propostas ?? []
  const atual = lista.find((p) => p.id === selecionada) ?? lista[0]

  return (
    <div className="flex flex-col gap-sizes-large">
      <div>
        <h2 className="text-h3 font-medium text-surface-on-surface">Propostas</h2>
        <p className="text-span text-surface-on-surface-variant">
          Nada é aplicado em silêncio. Config aprovada vira um arquivo em configs/; código aprovado vira o branch local
          proposta/&lt;id&gt; (a pasta de trabalho não muda), para revisar, testar e abrir PR.
        </p>
      </div>
      {props.isLoading ? (
        <Carregando />
      ) : props.isError ? (
        <ErroApi erro={props.error} />
      ) : lista.length === 0 ? (
        <Vazio>Nenhuma proposta. A LLM revisora (tela LLM) cria propostas ao fim da revisão.</Vazio>
      ) : (
        <div className="grid gap-sizes-large xl:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
          <Table>
            <THead>
              <TR>
                <TH>Proposta</TH>
                <TH>Tipo</TH>
                <TH>Estado</TH>
                <TH>Criada</TH>
              </TR>
            </THead>
            <TBody>
              {lista.map((p) => (
                <TR
                  key={p.id}
                  onClick={() => setSelecionada(p.id)}
                  className={cn('cursor-pointer', p.id === atual?.id && 'bg-primary-container/40')}
                >
                  <TD className="font-medium">{p.titulo}</TD>
                  <TD>{p.tipo === 'codigo' ? 'código' : 'config'}</TD>
                  <TD>
                    <Badge variant={VARIANTE[p.estado]}>{p.estado}</Badge>
                  </TD>
                  <TD>{dataHora(p.criada_em)}</TD>
                </TR>
              ))}
            </TBody>
          </Table>
          {atual ? <Detalhe proposta={atual} /> : null}
        </div>
      )}
    </div>
  )
}

function Detalhe({ proposta: p }: { proposta: Proposta }) {
  const qc = useQueryClient()
  const aoTerminar = {
    onSuccess: (r: Proposta) => {
      toast.success(r.estado === 'aprovada' ? `Aprovada: ${r.resultado}` : 'Rejeitada')
      qc.invalidateQueries({ queryKey: ['propostas'] })
    },
    onError: (e: Error) => toast.error(e instanceof ApiError ? e.message : 'Falha'),
  }
  const aprovar = useMutation({ mutationFn: () => chamar('aprovar_proposta', { id: p.id }), ...aoTerminar })
  const rejeitar = useMutation({
    mutationFn: (motivo: string) => chamar('rejeitar_proposta', { id: p.id, motivo }),
    ...aoTerminar,
  })

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-sizes-micro">
          {p.titulo} <Badge variant={VARIANTE[p.estado]}>{p.estado}</Badge>
        </CardTitle>
        <CardDescription>
          {p.id}
          {p.origem ? ` · sessão ${p.origem}` : ''}
          {p.resultado ? ` · ${p.resultado}` : ''}
        </CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-sizes-base">
        <p className="whitespace-pre-wrap text-span-lg text-surface-on-surface">{p.justificativa}</p>
        {p.tipo === 'config' ? (
          <div className="flex flex-col gap-sizes-micro text-span-lg">
            <span>
              Base: <code>{p.config_base ?? 'padrões do config.py'}</code> → nova: <code>configs/{p.config_nome}.toml</code>
            </span>
            <Table>
              <THead>
                <TR>
                  <TH>Parâmetro</TH>
                  <TH className="text-right">Valor proposto</TH>
                </TR>
              </THead>
              <TBody>
                {Object.entries({ ...p.valores, ...p.dados }).map(([k, v]) => (
                  <TR key={k}>
                    <TD>
                      <code>{k}</code>
                    </TD>
                    <TD className="text-right tabular-nums">{String(v)}</TD>
                  </TR>
                ))}
              </TBody>
            </Table>
          </div>
        ) : (
          <pre className="max-h-[50vh] overflow-auto rounded-radius-md bg-surface-surface-container p-sizes-base text-span">
            {(p.diff ?? '').split('\n').map((linha, i) => (
              <div
                key={i}
                className={cn(
                  linha.startsWith('+') && !linha.startsWith('+++') && 'text-success-success',
                  linha.startsWith('-') && !linha.startsWith('---') && 'text-error-error',
                )}
              >
                {linha || ' '}
              </div>
            ))}
          </pre>
        )}
        {p.estado === 'pendente' ? (
          <div className="flex gap-sizes-micro">
            <Button onClick={() => aprovar.mutate()} disabled={aprovar.isPending}>
              Aprovar
            </Button>
            <Button
              variant="outline"
              onClick={() => {
                const motivo = window.prompt('Motivo da rejeição (opcional):') ?? ''
                rejeitar.mutate(motivo)
              }}
            >
              Rejeitar
            </Button>
          </div>
        ) : null}
      </CardContent>
    </Card>
  )
}
