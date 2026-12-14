import { useNavigate, useSearch } from '@tanstack/react-router'
import { useState } from 'react'
import { toast } from 'sonner'

import { Campo } from '@/componentes/Campo'
import { useFazendas } from '@/features/fazendas/hooks/useFazendas'
import { useCriarJob, useOpcoes, useRuns } from '@/componentes/hooks'
import { ApiError } from '@/infra/api/client'
import { chamar, type Modelo } from '@/infra/api/operacao'
import { Button } from '@/shadcn/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { Input } from '@/shadcn/ui/input'
import { Select } from '@/shadcn/ui/select'

type Tipo = Modelo<'EntradaCriarJob'>['tipo']

const DESCRICAO: Record<Tipo, string> = {
  treino: 'Treina o RL (main.py) e avalia no fim contra sem agente e heurístico. Várias seeds = um job por seed.',
  avaliacao: 'Reavalia um run existente e grava avaliação e trace (main.py --run).',
  testes: 'Roda os testes rápidos (pytest -m "not slow").',
  protocolo: 'Protocolo da Tabela II (scripts/protocolo). avaliar_controladores e braco_sa levam horas nos 92 dias.',
}

const SCRIPT: Record<string, string> = {
  avaliar_controladores: 'avaliar_controladores: base, regras e RL (5 seeds × 20 mil episódios)',
  braco_sa: 'braco_sa: plano do SA com previsão perfeita',
  agregar: 'agregar: monta a Tabela II a partir das saídas',
}

/** Monta e dispara treinos, avaliações, testes e o protocolo da Tabela II. */
export function FormularioExperimento() {
  const opcoes = useOpcoes()
  const runs = useRuns()
  const criar = useCriarJob()
  const navegar = useNavigate()
  const fazendas = useFazendas()
  // A tela Dados e fazendas abre este formulário já com ?fonte=fems&fazenda=FAZ-NNN.
  const busca = useSearch({ strict: false }) as { fonte?: string; fazenda?: string }
  const [tipo, setTipo] = useState<Tipo>('treino')
  const [config, setConfig] = useState('rapido.toml')
  const [seeds, setSeeds] = useState('')
  const [fonte, setFonte] = useState(busca.fonte ?? '')
  const [fazenda, setFazenda] = useState(busca.fazenda ?? '')
  const [divisao, setDivisao] = useState('')
  const [runId, setRunId] = useState('')
  const [script, setScript] = useState('braco_sa')
  const [nDias, setNDias] = useState('5')
  const [enviando, setEnviando] = useState(false)

  const usaMain = tipo === 'treino' || tipo === 'avaliacao'
  const runsLocais = (runs.data?.runs ?? []).filter((r) => r.origem === 'local')
  const listaSeeds = seeds
    .split(/[\s,;]+/)
    .filter(Boolean)
    .map(Number)
    .filter((n) => Number.isInteger(n) && n >= 0)

  function erro(e: unknown) {
    toast.error(e instanceof ApiError ? e.message : 'Falha ao criar o job')
  }

  async function enviar() {
    const parametros: Modelo<'ParametrosJob'> = {}
    if (usaMain) {
      if (config) parametros.config = config
      if (fonte) parametros.fonte = fonte
      if (fazenda) parametros.fazenda = fazenda
      if (divisao) parametros.divisao = divisao
    }
    if (tipo === 'avaliacao') parametros.run_id = runId || runsLocais[0]?.run_id
    if (tipo === 'protocolo') {
      parametros.script = script as Modelo<'ParametrosJob'>['script']
      if (script === 'braco_sa' && nDias) parametros.n_dias = Number(nDias)
    }
    setEnviando(true)
    try {
      if (tipo === 'treino' && listaSeeds.length > 1) {
        const r = await chamar('criar_lote', { tipo, parametros, seeds: listaSeeds })
        toast.success(`${r.jobs.length} jobs na fila (um por seed)`)
      } else {
        if (tipo === 'treino' && listaSeeds.length === 1) parametros.seed = listaSeeds[0]
        const j = await criar.mutateAsync({ tipo, parametros })
        toast.success(`Job ${j.job_id} criado`)
      }
      navegar({ to: '/jobs' })
    } catch (e) {
      erro(e)
    } finally {
      setEnviando(false)
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Novo experimento</CardTitle>
        <CardDescription>{DESCRICAO[tipo]} Um job roda por vez; os outros esperam na fila.</CardDescription>
      </CardHeader>
      <CardContent className="grid gap-sizes-base md:grid-cols-3">
        <Campo rotulo="Tipo">
          <Select value={tipo} onChange={(e) => setTipo(e.target.value as Tipo)}>
            <option value="treino">Treino</option>
            <option value="avaliacao">Avaliação de um run</option>
            <option value="testes">Testes</option>
            <option value="protocolo">Protocolo da Tabela II</option>
          </Select>
        </Campo>
        {tipo === 'avaliacao' && (
          <Campo rotulo="Run">
            <Select value={runId} onChange={(e) => setRunId(e.target.value)}>
              {runsLocais.map((r) => (
                <option key={r.run_id} value={r.run_id}>
                  {r.rotulo ? `${r.rotulo} · ${r.run_id}` : r.run_id}
                </option>
              ))}
            </Select>
          </Campo>
        )}
        {tipo === 'protocolo' && (
          <>
            <Campo rotulo="Script">
              <Select value={script} onChange={(e) => setScript(e.target.value)}>
                {opcoes.data?.scripts_protocolo.map((s) => (
                  <option key={s} value={s}>
                    {SCRIPT[s] ?? s}
                  </option>
                ))}
              </Select>
            </Campo>
            {script === 'braco_sa' && (
              <Campo rotulo="Dias de teste (1 a 92)">
                <Input type="number" min={1} max={92} value={nDias} onChange={(e) => setNDias(e.target.value)} />
              </Campo>
            )}
          </>
        )}
        {usaMain && (
          <>
            <Campo rotulo="Config (configs/, editável em Ambiente)">
              <Select value={config} onChange={(e) => setConfig(e.target.value)}>
                <option value="">padrão (config.py)</option>
                {opcoes.data?.configs.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </Select>
            </Campo>
            {tipo === 'treino' && (
              <Campo rotulo="Seeds (vazio = sorteada; ex.: 11, 29, 47)">
                <Input value={seeds} onChange={(e) => setSeeds(e.target.value)} />
              </Campo>
            )}
            <Campo rotulo="Fonte de dados">
              <Select value={fonte} onChange={(e) => setFonte(e.target.value)}>
                <option value="">da config / padrão</option>
                {opcoes.data?.fontes.map((f) => (
                  <option key={f} value={f}>
                    {f}
                  </option>
                ))}
              </Select>
            </Campo>
            <Campo rotulo="Fazenda (ex.: FAZ-002)">
              <Input
                list="fazendas-fems"
                value={fazenda}
                onChange={(e) => setFazenda(e.target.value)}
                placeholder="da config / padrão"
              />
              <datalist id="fazendas-fems">
                {fazendas.data?.map((f) => (
                  <option key={f.id} value={f.id}>
                    {f.nome}
                  </option>
                ))}
              </datalist>
            </Campo>
            <Campo rotulo="Divisão treino/validação/teste (% dos dias)">
              <Select value={divisao} onChange={(e) => setDivisao(e.target.value)}>
                <option value="">da config / sem divisão</option>
                {opcoes.data?.divisoes_detalhe.map((d) => (
                  <option key={d.nome} value={d.nome}>
                    {d.nome} — {d.resumo}
                  </option>
                ))}
              </Select>
            </Campo>
          </>
        )}
        <div className="flex items-end md:col-span-3">
          <Button onClick={enviar} disabled={enviando || (tipo === 'avaliacao' && runsLocais.length === 0)}>
            Pôr na fila
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}
