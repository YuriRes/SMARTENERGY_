import { useState } from 'react'
import { toast } from 'sonner'

import { useCriarJob, useOpcoes, useRuns } from '@/componentes/hooks'
import { ApiError } from '@/infra/api/client'
import type { Modelo } from '@/infra/api/operacao'
import { Button } from '@/shadcn/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { Input } from '@/shadcn/ui/input'
import { Label } from '@/shadcn/ui/label'
import { Select } from '@/shadcn/ui/select'

type Tipo = Modelo<'EntradaCriarJob'>['tipo']

const DESCRICAO: Record<Tipo, string> = {
  treino: 'Treina um run novo (main.py) e avalia no fim.',
  avaliacao: 'Reavalia um run existente e grava avaliacao.json (main.py --run).',
  testes: 'Roda os testes rápidos (pytest -m "not slow").',
}

export function NovoJob({ aoCriar }: { aoCriar: (jobId: string) => void }) {
  const opcoes = useOpcoes()
  const runs = useRuns()
  const criar = useCriarJob()
  const [tipo, setTipo] = useState<Tipo>('treino')
  const [config, setConfig] = useState('rapido.toml')
  const [seed, setSeed] = useState('')
  const [fonte, setFonte] = useState('')
  const [fazenda, setFazenda] = useState('')
  const [divisao, setDivisao] = useState('')
  const [runId, setRunId] = useState('')

  const usaMain = tipo !== 'testes'
  const runsLocais = (runs.data?.runs ?? []).filter((r) => r.origem === 'local')

  function enviar() {
    const parametros: Modelo<'ParametrosJob'> = {}
    if (usaMain) {
      if (config) parametros.config = config
      if (fonte) parametros.fonte = fonte
      if (fazenda) parametros.fazenda = fazenda
      if (divisao) parametros.divisao = divisao
    }
    if (tipo === 'treino' && seed !== '') parametros.seed = Number(seed)
    if (tipo === 'avaliacao') parametros.run_id = runId || runsLocais[0]?.run_id
    criar.mutate(
      { tipo, parametros },
      {
        onSuccess: (job) => {
          toast.success(`Job ${job.job_id} criado (${job.estado === 'rodando' ? 'rodando' : 'na fila'})`)
          aoCriar(job.job_id)
        },
        onError: (e) => toast.error(e instanceof ApiError ? e.message : 'Falha ao criar o job'),
      },
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Novo job</CardTitle>
        <CardDescription>{DESCRICAO[tipo]} Um job roda por vez; os outros esperam na fila.</CardDescription>
      </CardHeader>
      <CardContent className="grid gap-sizes-base md:grid-cols-3">
        <Campo rotulo="Tipo">
          <Select value={tipo} onChange={(e) => setTipo(e.target.value as Tipo)}>
            <option value="treino">Treino</option>
            <option value="avaliacao">Avaliação de um run</option>
            <option value="testes">Testes</option>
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
        {usaMain && (
          <>
            <Campo rotulo="Config (configs/)">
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
              <Campo rotulo="Seed (vazio = sorteada)">
                <Input type="number" min={0} value={seed} onChange={(e) => setSeed(e.target.value)} />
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
              <Input value={fazenda} onChange={(e) => setFazenda(e.target.value)} placeholder="da config / padrão" />
            </Campo>
            <Campo rotulo="Divisão">
              <Select value={divisao} onChange={(e) => setDivisao(e.target.value)}>
                <option value="">da config / sem divisão</option>
                {opcoes.data?.divisoes.map((d) => (
                  <option key={d} value={d}>
                    {d}
                  </option>
                ))}
              </Select>
            </Campo>
          </>
        )}
        <div className="flex items-end md:col-span-3">
          <Button onClick={enviar} disabled={criar.isPending || (tipo === 'avaliacao' && runsLocais.length === 0)}>
            Pôr na fila
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}

function Campo({ rotulo, children }: { rotulo: string; children: React.ReactNode }) {
  return (
    <div className="flex flex-col gap-sizes-nano">
      <Label>{rotulo}</Label>
      {children}
    </div>
  )
}
