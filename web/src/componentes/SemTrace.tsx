import { useNavigate } from '@tanstack/react-router'
import { toast } from 'sonner'

import { ApiError } from '@/infra/api/client'
import { Button } from '@/shadcn/ui/button'

import { Vazio } from './Aviso'
import { useCriarJob } from './hooks'

/** Aviso para runs sem trace da avaliação, com o botão que põe a reavaliação na fila. */
export function SemTrace({ runId, erro }: { runId: string; erro: unknown }) {
  const criar = useCriarJob()
  const navegar = useNavigate()
  const mensagem = erro instanceof ApiError ? erro.message : 'Falha ao ler o run.'
  return (
    <Vazio>
      <div className="flex flex-col items-center gap-sizes-base">
        {mensagem}
        <Button
          size="sm"
          disabled={criar.isPending}
          onClick={() =>
            criar.mutate(
              { tipo: 'avaliacao', parametros: { run_id: runId } },
              {
                onSuccess: (j) => {
                  toast.success(`Avaliação na fila (job ${j.job_id})`)
                  navegar({ to: '/jobs' })
                },
                onError: (e) => toast.error(e instanceof ApiError ? e.message : 'Falha ao criar o job'),
              },
            )
          }
        >
          Avaliar de novo
        </Button>
      </div>
    </Vazio>
  )
}
