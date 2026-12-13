import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { toast } from 'sonner'

import { Carregando, ErroApi, Vazio } from '@/componentes/Aviso'
import { AreaTexto } from '@/componentes/AreaTexto'
import { Campo } from '@/componentes/Campo'
import { dataHora } from '@/componentes/formatos'
import { ApiError } from '@/infra/api/client'
import { chamar, type Modelo } from '@/infra/api/operacao'
import { cn } from '@/shadcn/lib/utils'
import { Button } from '@/shadcn/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { Input } from '@/shadcn/ui/input'
import { Select } from '@/shadcn/ui/select'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'

import { Conversa, EstadoSessao } from './Conversa'

type Entrada = Modelo<'EntradaIniciarLLM'>

/** Chat sobre a bancada e LLM revisora, com as operações do dashboard como ferramentas. */
export function LlmPage() {
  const sessoes = useQuery({
    queryKey: ['llm-sessoes'],
    queryFn: () => chamar('listar_sessoes_llm'),
    refetchInterval: 3_000,
  })
  const [selecionada, setSelecionada] = useState<string | null>(null)
  const lista = sessoes.data?.sessoes ?? []
  const atual = selecionada ?? lista[0]?.id ?? null

  return (
    <div className="flex flex-col gap-sizes-large">
      <div>
        <h2 className="text-h3 font-medium text-surface-on-surface">LLM</h2>
        <p className="text-span text-surface-on-surface-variant">
          A LLM usa as mesmas operações do dashboard (ler runs, pôr jobs na fila, esperar, ver fazendas). Ela não grava
          nada: mudanças viram propostas, aprovadas por você em Propostas.
        </p>
      </div>
      <div className="grid gap-sizes-large xl:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
        <div className="flex flex-col gap-sizes-large">
          <NovaSessao aoCriar={setSelecionada} />
          {sessoes.isLoading ? (
            <Carregando />
          ) : sessoes.isError ? (
            <ErroApi erro={sessoes.error} />
          ) : lista.length === 0 ? (
            <Vazio>Nenhuma sessão ainda.</Vazio>
          ) : (
            <Table>
              <THead>
                <TR>
                  <TH>Sessão</TH>
                  <TH>Modo</TH>
                  <TH>Estado</TH>
                  <TH>Criada</TH>
                </TR>
              </THead>
              <TBody>
                {lista.map((s) => (
                  <TR
                    key={s.id}
                    onClick={() => setSelecionada(s.id)}
                    className={cn('cursor-pointer', s.id === atual && 'bg-primary-container/40')}
                  >
                    <TD>
                      <div className="font-medium">{s.titulo}</div>
                      <div className="text-span-micro text-surface-on-surface-variant">
                        {s.provedor} · {s.modelo}
                      </div>
                    </TD>
                    <TD>{s.modo}</TD>
                    <TD>
                      <EstadoSessao estado={s.estado} />
                    </TD>
                    <TD>{dataHora(s.criada_em)}</TD>
                  </TR>
                ))}
              </TBody>
            </Table>
          )}
        </div>
        {atual ? <Conversa key={atual} sessaoId={atual} /> : null}
      </div>
    </div>
  )
}

function NovaSessao({ aoCriar }: { aoCriar: (id: string) => void }) {
  const opcoes = useQuery({ queryKey: ['llm-opcoes'], queryFn: () => chamar('opcoes_llm') })
  const qc = useQueryClient()
  const [provedor, setProvedor] = useState<Entrada['provedor'] | ''>('')
  const [modelo, setModelo] = useState('')
  const [modo, setModo] = useState<NonNullable<Entrada['modo']>>('chat')
  const [mensagem, setMensagem] = useState('')
  const iniciar = useMutation({ mutationFn: (e: Entrada) => chamar('iniciar_llm', e) })

  const provedores = opcoes.data?.provedores ?? []
  const escolhido = provedores.find((p) => p.nome === provedor) ?? provedores.find((p) => p.disponivel)

  function enviar() {
    if (!escolhido) return
    iniciar.mutate(
      { provedor: escolhido.nome, modelo: modelo || null, modo, mensagem },
      {
        onSuccess: (s) => {
          setMensagem('')
          qc.invalidateQueries({ queryKey: ['llm-sessoes'] })
          aoCriar(s.id)
        },
        onError: (e) => toast.error(e instanceof ApiError ? e.message : 'Falha ao iniciar'),
      },
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Nova sessão</CardTitle>
        <CardDescription>
          Provedores e chaves vêm do .env do servidor. Revisora: audita a bancada e termina com uma proposta.
        </CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-sizes-base">
        <div className="grid grid-cols-1 gap-sizes-base sm:grid-cols-3">
          <Campo rotulo="Provedor">
            <Select
              value={escolhido?.nome ?? ''}
              onChange={(e) => setProvedor(e.target.value as Entrada['provedor'])}
            >
              {provedores.map((p) => (
                <option key={p.nome} value={p.nome} disabled={!p.disponivel}>
                  {p.nome}
                  {p.disponivel ? '' : ' (não configurado)'}
                </option>
              ))}
            </Select>
          </Campo>
          <Campo rotulo="Modelo">
            <Input value={modelo} onChange={(e) => setModelo(e.target.value)} placeholder={escolhido?.modelo_padrao} />
          </Campo>
          <Campo rotulo="Modo">
            <Select
              value={modo}
              onChange={(e) => {
                const m = e.target.value as typeof modo
                setModo(m)
                if (m === 'revisora' && !mensagem) setMensagem(opcoes.data?.objetivo_revisora ?? '')
              }}
            >
              <option value="chat">chat</option>
              <option value="revisora">revisora</option>
            </Select>
          </Campo>
        </div>
        <AreaTexto
          value={mensagem}
          onChange={(e) => setMensagem(e.target.value)}
          placeholder="Ex.: Qual run teve o menor custo e por quê?"
        />
        {provedores.length > 0 && !provedores.some((p) => p.disponivel) ? (
          <p className="text-span text-error-error">
            Nenhum provedor configurado. No .env: {provedores.map((p) => p.como_configurar).join(' · ')}.
          </p>
        ) : null}
        <div>
          <Button onClick={enviar} disabled={!escolhido || !mensagem.trim() || iniciar.isPending}>
            {iniciar.isPending ? 'Iniciando…' : 'Iniciar'}
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}

