import { useQueryClient } from '@tanstack/react-query'
import { useEffect, useRef, useState } from 'react'

import { EstadoJob } from '@/componentes/EstadoJob'
import { chaves } from '@/componentes/hooks'
import { chamar, type Modelo } from '@/infra/api/operacao'
import { Button } from '@/shadcn/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'

/**
 * Log do job ao vivo: lê só o trecho novo a cada segundo enquanto o job não termina.
 * Use com `key={jobId}` para recomeçar do zero ao trocar de job.
 */
export function LogDoJob({ jobId, aoCancelar }: { jobId: string; aoCancelar: (id: string) => void }) {
  const [texto, setTexto] = useState('')
  const [job, setJob] = useState<Modelo<'Job'> | null>(null)
  const posicao = useRef(0)
  const caixa = useRef<HTMLPreElement>(null)
  const qc = useQueryClient()

  useEffect(() => {
    let vivo = true
    let timer: ReturnType<typeof setTimeout>

    async function ler() {
      try {
        const r = await chamar('ler_log_job', { job_id: jobId, desde: posicao.current })
        if (!vivo) return
        posicao.current = r.proximo
        if (r.texto) setTexto((t) => t + r.texto)
        setJob(r.job)
        const ativo = r.job.estado === 'rodando' || r.job.estado === 'na_fila'
        if (ativo || r.texto) timer = setTimeout(ler, 1000)
        else {
          // Job terminou: runs novos ou reavaliados aparecem em Resultados sem esperar.
          qc.invalidateQueries({ queryKey: chaves.runs })
          if (r.job.run_id) qc.invalidateQueries({ queryKey: chaves.run(r.job.run_id) })
        }
      } catch {
        if (vivo) timer = setTimeout(ler, 3000)
      }
    }
    ler()
    return () => {
      vivo = false
      clearTimeout(timer)
    }
  }, [jobId, qc])

  useEffect(() => {
    const el = caixa.current
    if (el) el.scrollTop = el.scrollHeight
  }, [texto])

  const ativo = job && (job.estado === 'rodando' || job.estado === 'na_fila')
  return (
    <Card>
      <CardHeader className="flex-row items-start justify-between">
        <div className="flex flex-col gap-sizes-nano">
          <CardTitle className="flex items-center gap-sizes-micro">
            Job {jobId} {job && <EstadoJob estado={job.estado} />}
          </CardTitle>
          <CardDescription>
            <code>{job?.comando.slice(1).join(' ')}</code>
            {job?.run_id && <> · run {job.run_id}</>}
            {job?.erro && <> · {job.erro}</>}
          </CardDescription>
        </div>
        {ativo && (
          <Button variant="destructive" size="sm" onClick={() => aoCancelar(jobId)}>
            Cancelar
          </Button>
        )}
      </CardHeader>
      <CardContent>
        <pre
          ref={caixa}
          className="max-h-[480px] min-h-[200px] overflow-auto whitespace-pre-wrap rounded-radius-md bg-surface-surface-container-lowest p-sizes-base text-span text-surface-on-surface"
        >
          {texto || 'Sem saída ainda.'}
        </pre>
      </CardContent>
    </Card>
  )
}
