import { numero } from './formatos'

/**
 * Mapa de calor simples (linhas × 24 horas) em CSS, com a cor primária do tema.
 * A opacidade de cada célula é proporcional ao valor (0 = transparente, máximo = cheia).
 */
export function MapaDeCalor({ linhas, rotulos, unidade }: { linhas: number[][]; rotulos: string[]; unidade: string }) {
  const max = Math.max(1e-9, ...linhas.flat())
  return (
    <div className="overflow-x-auto">
      <div className="grid min-w-[640px] gap-px" style={{ gridTemplateColumns: `72px repeat(24, minmax(0, 1fr))` }}>
        <div />
        {Array.from({ length: 24 }, (_, h) => (
          <div key={h} className="text-center text-span-micro text-surface-on-surface-variant">
            {h}
          </div>
        ))}
        {linhas.map((linha, i) => (
          <div key={rotulos[i]} className="contents">
            <div className="pr-sizes-nano text-right text-span-micro text-surface-on-surface-variant">{rotulos[i]}</div>
            {linha.map((v, h) => (
              <div
                key={h}
                title={`${rotulos[i]} ${h} h: ${numero(v)} ${unidade}`}
                className="h-sizes-base rounded-radius-sm bg-primary-primary"
                style={{ opacity: 0.08 + 0.92 * (v / max) }}
              />
            ))}
          </div>
        ))}
      </div>
      <p className="mt-sizes-micro text-span text-surface-on-surface-variant">
        Mais escuro = maior. Máximo: {numero(max)} {unidade}.
      </p>
    </div>
  )
}
