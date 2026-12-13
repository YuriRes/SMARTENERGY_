import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Download } from 'lucide-react'
import { toast } from 'sonner'

import { chaves, useRun } from '@/componentes/hooks'
import { ApiError } from '@/infra/api/client'
import { chamar } from '@/infra/api/operacao'
import { Button } from '@/shadcn/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'

const BASE = import.meta.env.VITE_API_BASE ?? ''

function erro(e: unknown) {
  toast.error(e instanceof ApiError ? e.message : 'Falha na operação')
}

export function ExportarArquivar({ runId }: { runId: string }) {
  const qc = useQueryClient()
  const run = useRun(runId)
  const exportar = useMutation({ mutationFn: () => chamar('exportar_run', { run_id: runId }), onError: erro })
  const arquivar = useMutation({
    mutationFn: () => chamar('arquivar_run', { run_id: runId }),
    onError: erro,
    onSuccess: () => {
      toast.success('Run arquivado em resultados/runs. Falta commitar a pasta.')
      qc.invalidateQueries({ queryKey: chaves.runs })
      qc.invalidateQueries({ queryKey: chaves.run(runId) })
    },
  })
  const resumo = run.data?.resumo

  return (
    <div className="grid gap-sizes-large xl:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle>Exportar para artigo</CardTitle>
          <CardDescription>
            Gera curva de aprendizado e custo diário (PNG e PDF), tabela por controlador (CSV e LaTeX) e
            origem.json (seed, commit, config e período), na pasta exportado/ do run.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-sizes-base">
          {resumo && !resumo.citavel && (
            <p className="rounded-radius-md bg-warning-container p-sizes-mini text-span-lg text-warning-on-container">
              Este run não é citável (treino, seleção e avaliação nos mesmos dias). Use só para conferência.
            </p>
          )}
          <Button className="self-start" onClick={() => exportar.mutate()} disabled={exportar.isPending}>
            Gerar arquivos
          </Button>
          {exportar.data && (
            <ul className="flex flex-col gap-sizes-nano">
              {exportar.data.arquivos.map((a) => (
                <li key={a}>
                  <a
                    className="inline-flex items-center gap-sizes-nano text-span-lg text-primary-primary hover:underline"
                    href={`${BASE}/api/runs/${encodeURIComponent(runId)}/exportado/${encodeURIComponent(a)}`}
                    download
                  >
                    <Download className="size-4" /> {a}
                  </a>
                </li>
              ))}
            </ul>
          )}
        </CardContent>
      </Card>
      <Card>
        <CardHeader>
          <CardTitle>Arquivar no git</CardTitle>
          <CardDescription>
            Copia as partes leves (meta, avaliação, trace, curva reduzida e Q-tables em .npz) para
            resultados/runs/{runId}/. Depois é commitar essa pasta num branch e abrir PR.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-sizes-base">
          {resumo?.origem === 'arquivado' ? (
            <p className="text-span-lg text-surface-on-surface-variant">Este run já vem do arquivo do git.</p>
          ) : resumo?.arquivado ? (
            <p className="text-span-lg text-surface-on-surface-variant">Já arquivado. Arquivar de novo sobrescreve a cópia.</p>
          ) : null}
          {resumo?.origem === 'local' && (
            <Button className="self-start" variant="secondary" onClick={() => arquivar.mutate()} disabled={arquivar.isPending}>
              Arquivar
            </Button>
          )}
          {arquivar.data && (
            <div className="text-span-lg">
              <p>Gravado em <code>{arquivar.data.pasta}</code>:</p>
              <ul className="list-disc pl-sizes-large">
                {arquivar.data.arquivos.map((a) => (
                  <li key={a}>{a}</li>
                ))}
              </ul>
              <p className="mt-sizes-micro text-surface-on-surface-variant">
                Para versionar: <code>git add resultados/runs/{runId}</code> e commit.
              </p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
