import { FormularioExperimento } from './FormularioExperimento'

export function ExperimentosPage() {
  return (
    <div className="flex flex-col gap-sizes-large">
      <div>
        <h2 className="text-h3 font-medium text-surface-on-surface">Experimentos</h2>
        <p className="text-span text-surface-on-surface-variant">
          Escolha a config (Ambiente e Controladores), a base e as seeds, e ponha na fila. Cada run guarda a config,
          a seed, o hash dos dados e o commit. O acompanhamento fica em Jobs; o resultado, em Resultados.
        </p>
      </div>
      <FormularioExperimento />
    </div>
  )
}
