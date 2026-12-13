import { useState } from 'react'

import { Carregando, ErroApi, Vazio } from '@/componentes/Aviso'
import { useRuns } from '@/componentes/hooks'

import { ComparacaoRuns } from './ComparacaoRuns'
import { DetalheRun } from './DetalheRun'
import { TabelaRuns } from './TabelaRuns'

const MAX_COMPARAR = 5

export function ResultadosPage() {
  const runs = useRuns()
  const [selecionados, setSelecionados] = useState<string[]>([])

  function alternar(id: string) {
    setSelecionados((s) =>
      s.includes(id) ? s.filter((x) => x !== id) : s.length >= MAX_COMPARAR ? s : [...s, id],
    )
  }

  return (
    <div className="flex flex-col gap-sizes-large">
      <div>
        <h2 className="text-h3 font-medium text-surface-on-surface">Resultados</h2>
        <p className="text-span text-surface-on-surface-variant">
          Marque um run para ver o detalhe, ou até {MAX_COMPARAR} para comparar lado a lado.
        </p>
      </div>
      {runs.isLoading ? (
        <Carregando />
      ) : runs.isError ? (
        <ErroApi erro={runs.error} />
      ) : !runs.data || runs.data.runs.length === 0 ? (
        <Vazio>Nenhum run em outputs/runs nem em resultados/runs. Rode um treino pela página Jobs.</Vazio>
      ) : (
        <>
          <TabelaRuns runs={runs.data.runs} selecionados={selecionados} alternar={alternar} />
          {selecionados.length === 1 && <DetalheRun runId={selecionados[0]} />}
          {selecionados.length > 1 && <ComparacaoRuns runIds={selecionados} />}
        </>
      )}
    </div>
  )
}
