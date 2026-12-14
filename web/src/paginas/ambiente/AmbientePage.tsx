import { Campo } from '@/componentes/Campo'
import { EditorConfig } from '@/componentes/EditorConfig'
import { useOpcoes } from '@/componentes/hooks'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { Input } from '@/shadcn/ui/input'
import { Select } from '@/shadcn/ui/select'

type Dados = Record<string, string | number>

function SecaoDados({ dados, setDados }: { dados: Dados; setDados: (d: Dados) => void }) {
  const opcoes = useOpcoes()
  const muda = (k: string, v: string) => setDados({ ...dados, [k]: v })
  return (
    <Card>
      <CardHeader>
        <CardTitle>Base e divisão ([dados])</CardTitle>
        <CardDescription>
          A tarifa e as séries de geração e carga vêm da base escolhida aqui. Sem divisão, treino e avaliação
          usam os mesmos dias e o run não é citável.
        </CardDescription>
      </CardHeader>
      <CardContent className="grid gap-sizes-base md:grid-cols-4">
        <Campo rotulo="Fonte">
          <Select value={String(dados.fonte ?? '')} onChange={(e) => muda('fonte', e.target.value)}>
            <option value="">padrão (janeiro do FEMS)</option>
            {opcoes.data?.fontes.map((f) => (
              <option key={f} value={f}>
                {f}
              </option>
            ))}
          </Select>
        </Campo>
        <Campo rotulo="Fazenda">
          <Input value={String(dados.fazenda ?? '')} onChange={(e) => muda('fazenda', e.target.value)} placeholder="FAZ-002" />
        </Campo>
        <Campo rotulo="Divisão treino/validação/teste (% dos dias)">
          <Select value={String(dados.divisao ?? '')} onChange={(e) => muda('divisao', e.target.value)}>
            <option value="">sem divisão</option>
            {opcoes.data?.divisoes_detalhe.map((d) => (
              <option key={d.nome} value={d.nome}>
                {d.nome} — {d.resumo}
              </option>
            ))}
          </Select>
        </Campo>
        <Campo rotulo="Caminho (só planilha / fems-parquet)">
          <Input value={String(dados.caminho ?? '')} onChange={(e) => muda('caminho', e.target.value)} placeholder="fora do repositório" />
        </Campo>
      </CardContent>
    </Card>
  )
}

export function AmbientePage() {
  return (
    <div className="flex flex-col gap-sizes-large">
      <div>
        <h2 className="text-h3 font-medium text-surface-on-surface">Ambiente</h2>
        <p className="text-span text-surface-on-surface-variant">
          Física da fazenda, limites, metas e pesos da recompensa. Mudanças aqui viram um arquivo de configuração;
          mudança de lógica (código) vira proposta.
        </p>
      </div>
      <EditorConfig pagina="ambiente" extra={(dados, setDados) => <SecaoDados dados={dados} setDados={setDados} />} />
    </div>
  )
}
