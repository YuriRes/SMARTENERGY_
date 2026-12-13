// Cliente tipado das operações da camada de serviço (POST /api/op/<nome>).
// Os tipos vêm de esquema.gen.ts, gerado do OpenAPI do servidor: `npm run gerar-cliente`.
// Ninguém escreve tipo de resposta à mão: operação nova no Python aparece aqui ao regerar.
import { api } from './client'
import type { components, operations } from './esquema.gen'

export type NomeOperacao = Exclude<keyof operations, 'saude'>

type Entrada<O extends NomeOperacao> = operations[O] extends {
  requestBody: { content: { 'application/json': infer E } }
}
  ? E
  : undefined

type Saida<O extends NomeOperacao> = operations[O] extends {
  responses: { 200: { content: { 'application/json': infer S } } }
}
  ? S
  : never

/** Tipo de um modelo do esquema, ex.: `Modelo<'Job'>`. */
export type Modelo<N extends keyof components['schemas']> = components['schemas'][N]

export function chamar<O extends NomeOperacao>(
  nome: O,
  ...entrada: Entrada<O> extends undefined ? [] : [Entrada<O>]
): Promise<Saida<O>> {
  return api.post<Saida<O>>(`/api/op/${nome}`, entrada[0] ?? {})
}
