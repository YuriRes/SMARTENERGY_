import { useQuery, useQueryClient } from '@tanstack/react-query'
import { RotateCcw } from 'lucide-react'
import { useState, type ReactNode } from 'react'
import { toast } from 'sonner'

import { ApiError } from '@/infra/api/client'
import { chamar, type Modelo } from '@/infra/api/operacao'
import { cn } from '@/shadcn/lib/utils'
import { Button } from '@/shadcn/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { Input } from '@/shadcn/ui/input'
import { Select } from '@/shadcn/ui/select'

import { Carregando, ErroApi } from './Aviso'
import { Campo } from './Campo'
import { chaves, useOpcoes } from './hooks'

type Pagina = Modelo<'ParametroConfig'>['pagina']
type Dados = Record<string, string | number>

/**
 * Editor de um arquivo de configs/ gerado do esquema da config tipada.
 * Um parâmetro novo em config.py aparece aqui sozinho, na seção do comentário dele.
 * `pagina` escolhe quais parâmetros mostrar; o arquivo salvo leva todos.
 * `extra` recebe os dados e o setter da seção [dados] (usado na tela Ambiente).
 */
export function EditorConfig({
  pagina,
  extra,
}: {
  pagina: Pagina
  extra?: (dados: Dados, setDados: (d: Dados) => void) => ReactNode
}) {
  const qc = useQueryClient()
  const esquema = useQuery({ queryKey: ['esquema-config'], queryFn: () => chamar('esquema_config'), staleTime: Infinity })
  const opcoes = useOpcoes()
  const [arquivo, setArquivo] = useState('')
  const [valores, setValores] = useState<Record<string, number>>({})
  const [dados, setDados] = useState<Dados>({})
  const [nome, setNome] = useState('')
  const [descricao, setDescricao] = useState('')
  const [filtro, setFiltro] = useState('')
  const [salvando, setSalvando] = useState(false)

  async function abrir(nomeArquivo: string) {
    setArquivo(nomeArquivo)
    if (!nomeArquivo) {
      setValores({})
      setDados({})
      setNome('')
      setDescricao('')
      return
    }
    try {
      const c = await chamar('ler_config', { nome: nomeArquivo })
      setValores(c.valores)
      setDados(c.dados ?? {})
      setNome(c.nome)
      setDescricao(c.descricao)
    } catch (e) {
      toast.error(e instanceof ApiError ? e.message : 'Falha ao ler a config')
    }
  }

  async function salvar() {
    if (!nome) {
      toast.error('Dê um nome ao arquivo (ex.: bateria-maior).')
      return
    }
    setSalvando(true)
    try {
      const c = await chamar('salvar_config', { nome, valores, dados, descricao })
      toast.success(`configs/${c.nome}.toml salvo`)
      setArquivo(`${c.nome}.toml`)
      qc.invalidateQueries({ queryKey: chaves.opcoes })
    } catch (e) {
      toast.error(e instanceof ApiError ? e.message : 'Falha ao salvar')
    } finally {
      setSalvando(false)
    }
  }

  if (esquema.isLoading) return <Carregando />
  if (esquema.isError || !esquema.data) return <ErroApi erro={esquema.error} />

  const params = esquema.data.parametros.filter(
    (p) =>
      p.pagina === pagina &&
      (!filtro || `${p.nome} ${p.descricao} ${p.secao}`.toLowerCase().includes(filtro.toLowerCase())),
  )
  const secoes = [...new Set(params.map((p) => p.secao))]
  const mudados = esquema.data.parametros.filter((p) => valores[p.nome] !== undefined && valores[p.nome] !== p.padrao)

  return (
    <div className="flex flex-col gap-sizes-large">
      <Card>
        <CardHeader>
          <CardTitle>Arquivo de configuração</CardTitle>
          <CardDescription>
            Abra um arquivo de configs/ ou parta dos padrões de config.py. Ao salvar, só o que muda vai para o
            arquivo, que você escolhe depois em Experimentos. {mudados.length} parâmetro(s) diferente(s) do padrão.
          </CardDescription>
        </CardHeader>
        <CardContent className="grid gap-sizes-base md:grid-cols-4">
          <Campo rotulo="Abrir">
            <Select value={arquivo} onChange={(e) => abrir(e.target.value)}>
              <option value="">padrões (config.py)</option>
              {opcoes.data?.configs.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </Select>
          </Campo>
          <Campo rotulo="Salvar como (configs/<nome>.toml)">
            <Input value={nome} onChange={(e) => setNome(e.target.value)} placeholder="ex.: bateria-maior" />
          </Campo>
          <Campo rotulo="Descrição (vai no cabeçalho)">
            <Input value={descricao} onChange={(e) => setDescricao(e.target.value)} />
          </Campo>
          <div className="flex items-end">
            <Button onClick={salvar} disabled={salvando}>
              Salvar
            </Button>
          </div>
        </CardContent>
      </Card>

      {extra?.(dados, setDados)}

      <Input
        className="max-w-md"
        placeholder="Filtrar parâmetros (nome, descrição ou seção)"
        value={filtro}
        onChange={(e) => setFiltro(e.target.value)}
      />

      {secoes.map((secao) => (
        <Card key={secao}>
          <CardHeader>
            <CardTitle>{secao}</CardTitle>
          </CardHeader>
          <CardContent className="grid gap-sizes-base md:grid-cols-2 xl:grid-cols-3">
            {params
              .filter((p) => p.secao === secao)
              .map((p) => {
                const valor = valores[p.nome] ?? p.padrao
                const mudou = valor !== p.padrao
                return (
                  <div
                    key={p.nome}
                    className={cn(
                      'flex flex-col gap-sizes-nano rounded-radius-md border p-sizes-mini',
                      mudou ? 'border-warning-warning bg-warning-container/40' : 'border-ui-outline/40',
                    )}
                    title={p.nota || undefined}
                  >
                    <div className="flex items-center justify-between gap-sizes-micro">
                      <code className="text-span-lg font-medium">{p.nome}</code>
                      {mudou && (
                        <Button
                          variant="ghost"
                          size="icon"
                          aria-label="Voltar ao padrão"
                          onClick={() =>
                            setValores((x) => {
                              const resto = { ...x }
                              delete resto[p.nome]
                              return resto
                            })
                          }
                        >
                          <RotateCcw className="size-4" />
                        </Button>
                      )}
                    </div>
                    <Input
                      type="number"
                      step={p.tipo === 'int' ? 1 : 'any'}
                      value={valor}
                      onChange={(e) => {
                        const v = e.target.value === '' ? p.padrao : Number(e.target.value)
                        setValores((x) => ({ ...x, [p.nome]: p.tipo === 'int' ? Math.round(v) : v }))
                      }}
                    />
                    <span className="text-span text-surface-on-surface-variant">
                      {p.descricao || '—'} · padrão {p.padrao}
                    </span>
                  </div>
                )
              })}
          </CardContent>
        </Card>
      ))}
    </div>
  )
}
