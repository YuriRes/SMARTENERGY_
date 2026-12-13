import { useQueryClient } from '@tanstack/react-query'
import { useEffect, useRef, useState } from 'react'
import { toast } from 'sonner'

import { AreaTexto } from '@/componentes/AreaTexto'
import { ApiError } from '@/infra/api/client'
import { chamar, type Modelo } from '@/infra/api/operacao'
import { cn } from '@/shadcn/lib/utils'
import { Badge, type BadgeProps } from '@/shadcn/ui/badge'
import { Button } from '@/shadcn/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shadcn/ui/card'

type Sessao = Modelo<'SessaoLLM'>
type Evento = Modelo<'EventoLLM'>

const VARIANTE: Record<Sessao['estado'], BadgeProps['variant']> = {
  rodando: 'primary',
  aguardando: 'success',
  erro: 'error',
  parada: 'warning',
}

export function EstadoSessao({ estado }: { estado: Sessao['estado'] }) {
  return <Badge variant={VARIANTE[estado]}>{estado === 'aguardando' ? 'respondeu' : estado}</Badge>
}

/** Conversa ao vivo: lê só os eventos novos enquanto a LLM trabalha. Use com `key={sessaoId}`. */
export function Conversa({ sessaoId }: { sessaoId: string }) {
  const [eventos, setEventos] = useState<Evento[]>([])
  const [sessao, setSessao] = useState<Sessao | null>(null)
  const [mensagem, setMensagem] = useState('')
  const [rodada, setRodada] = useState(0)
  const proximo = useRef(0)
  const fim = useRef<HTMLDivElement>(null)
  const qc = useQueryClient()

  useEffect(() => {
    let vivo = true
    let timer: ReturnType<typeof setTimeout>
    async function ler() {
      try {
        const r = await chamar('ler_llm', { id: sessaoId, desde: proximo.current })
        if (!vivo) return
        proximo.current = r.proximo
        if (r.eventos.length) setEventos((e) => [...e, ...r.eventos])
        setSessao(r.sessao)
        if (r.sessao.estado === 'rodando' || r.eventos.length) timer = setTimeout(ler, 1500)
        else qc.invalidateQueries({ queryKey: ['llm-sessoes'] })
      } catch {
        if (vivo) timer = setTimeout(ler, 3000)
      }
    }
    ler()
    return () => {
      vivo = false
      clearTimeout(timer)
    }
  }, [sessaoId, rodada, qc])

  useEffect(() => {
    fim.current?.scrollIntoView({ block: 'nearest' })
  }, [eventos])

  async function enviar() {
    try {
      await chamar('enviar_llm', { id: sessaoId, mensagem })
      setMensagem('')
      setRodada((r) => r + 1)
    } catch (e) {
      toast.error(e instanceof ApiError ? e.message : 'Falha ao enviar')
    }
  }

  async function parar() {
    await chamar('parar_llm', { id: sessaoId })
    toast.info('A sessão para depois da chamada em andamento.')
  }

  const rodando = sessao?.estado === 'rodando'
  return (
    <Card>
      <CardHeader className="flex-row items-start justify-between">
        <div className="flex flex-col gap-sizes-nano">
          <CardTitle className="flex items-center gap-sizes-micro">
            {sessao?.titulo ?? sessaoId} {sessao ? <EstadoSessao estado={sessao.estado} /> : null}
          </CardTitle>
          <span className="text-span text-surface-on-surface-variant">
            {sessao ? `${sessao.provedor} · ${sessao.modelo} · ${sessao.modo}` : ''}
          </span>
        </div>
        {rodando ? (
          <Button variant="outline" size="sm" onClick={parar}>
            Parar
          </Button>
        ) : null}
      </CardHeader>
      <CardContent className="flex flex-col gap-sizes-base">
        <div className="flex max-h-[65vh] flex-col gap-sizes-micro overflow-auto">
          {eventos.map((ev, i) => (
            <Mensagem key={i} evento={ev} />
          ))}
          {rodando ? <p className="text-span text-surface-on-surface-variant">pensando…</p> : null}
          <div ref={fim} />
        </div>
        {!rodando ? (
          <div className="flex flex-col gap-sizes-micro">
            <AreaTexto value={mensagem} onChange={(e) => setMensagem(e.target.value)} placeholder="Continuar a conversa…" />
            <div>
              <Button onClick={enviar} disabled={!mensagem.trim()}>
                Enviar
              </Button>
            </div>
          </div>
        ) : null}
      </CardContent>
    </Card>
  )
}

function Mensagem({ evento }: { evento: Evento }) {
  if (evento.tipo === 'ferramenta' || evento.tipo === 'resultado') {
    const chamada = evento.tipo === 'ferramenta'
    return (
      <details className="rounded-radius-sm border border-ui-outline/50 px-sizes-micro py-sizes-nano text-span">
        <summary className="cursor-pointer text-surface-on-surface-variant">
          {chamada ? '→ ' : '← '}
          <code>{evento.nome}</code>
          {chamada ? ` ${evento.texto.slice(0, 80)}` : ` (${evento.texto.length} caracteres)`}
        </summary>
        <pre className="mt-sizes-nano max-h-64 overflow-auto whitespace-pre-wrap text-span-micro">{evento.texto}</pre>
      </details>
    )
  }
  const estilo = {
    usuario: 'self-end bg-primary-container text-surface-on-surface',
    assistente: 'bg-surface-surface-container text-surface-on-surface',
    erro: 'bg-error-container text-error-on-container',
    fim: 'text-surface-on-surface-variant',
  }[evento.tipo]
  return (
    <div className={cn('max-w-[90%] whitespace-pre-wrap rounded-radius-md p-sizes-base text-span-lg', estilo)}>
      {evento.texto}
    </div>
  )
}
