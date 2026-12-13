import { useQuery } from '@tanstack/react-query'

import { Carregando, ErroApi } from '@/componentes/Aviso'
import { EditorConfig } from '@/componentes/EditorConfig'
import { chamar } from '@/infra/api/operacao'
import { Badge } from '@/shadcn/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'

export function ControladoresPage() {
  const lista = useQuery({ queryKey: ['controladores'], queryFn: () => chamar('listar_controladores') })

  return (
    <div className="flex flex-col gap-sizes-large">
      <div>
        <h2 className="text-h3 font-medium text-surface-on-surface">Controladores</h2>
        <p className="text-span text-surface-on-surface-variant">
          Quem decide as ações de cada hora. Todos passam pelo mesmo laço, com a mesma física e os mesmos dados.
        </p>
      </div>
      {lista.isLoading ? (
        <Carregando />
      ) : lista.isError || !lista.data ? (
        <ErroApi erro={lista.error} />
      ) : (
        <div className="grid gap-sizes-large xl:grid-cols-2">
          {lista.data.controladores.map((c) => (
            <Card key={c.nome}>
              <CardHeader>
                <CardTitle>
                  <code>{c.nome}</code>
                </CardTitle>
                <CardDescription>{c.descricao}</CardDescription>
              </CardHeader>
              <CardContent className="flex flex-col gap-sizes-base">
                <p className="text-span-lg">{c.como_rodar}</p>
                {c.parametros.length > 0 && (
                  <details>
                    <summary className="cursor-pointer text-span-lg text-primary-primary">
                      Parâmetros ({c.parametros.length})
                    </summary>
                    <div className="mt-sizes-micro max-h-[320px] overflow-auto">
                      <Table>
                        <THead>
                          <TR>
                            <TH>Nome</TH>
                            <TH>Valor padrão</TH>
                            <TH>Muda por</TH>
                          </TR>
                        </THead>
                        <TBody>
                          {c.parametros.map((p) => (
                            <TR key={p.nome} title={p.descricao}>
                              <TD>
                                <code>{p.nome}</code>
                              </TD>
                              <TD className="break-all">{p.valor}</TD>
                              <TD>
                                {p.editavel_na_config ? (
                                  <Badge variant="success">config</Badge>
                                ) : (
                                  <Badge variant="neutral">proposta de código</Badge>
                                )}
                              </TD>
                            </TR>
                          ))}
                        </TBody>
                      </Table>
                    </div>
                  </details>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}
      <div>
        <h3 className="text-h4 font-medium text-surface-on-surface">Hiperparâmetros do RL (IQL)</h3>
        <p className="text-span text-surface-on-surface-variant">
          Editados no mesmo arquivo de configuração da tela Ambiente.
        </p>
      </div>
      <EditorConfig pagina="controladores" />
    </div>
  )
}
