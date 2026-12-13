# Front do dashboard (`web/`): instruções para agentes

Complementa o `AGENTS.md` da raiz. Origem do código: `ORIGEM.md` (cópia do fems-ui).
Plano: `docs/plano/etapa-10-dashboard.md`. Guia: `docs/guias/dashboard.md`.

## Regras

1. **O front não calcula nada.** Todo dado vem de uma operação da camada de serviço
   (`src/smarty_energy/servico/operacoes.py`) chamada por `chamar('<operacao>', entrada)`
   (`src/infra/api/operacao.ts`). Se falta um dado, crie a operação no Python.
2. **Tipos gerados, não escritos à mão.** Depois de mudar uma operação ou modelo no Python:
   `npm run gerar-cliente` (atualiza `openapi.json` e `src/infra/api/esquema.gen.ts`). Use
   `Modelo<'NomeDoModelo'>` para tipar.
3. **Página nova = pasta nova** em `src/paginas/<nome>/` com `pagina.ts` (nome, rota, ícone,
   posição, componente). Menu e rotas se montam sozinhos; não há lista central.
4. **Componentes reutilizáveis** em `src/componentes/` (gráfico de curvas, tabela de
   controladores, avisos, hooks do TanStack Query).
5. **Design system do fems-ui:** só tokens semânticos (`.designrules`, `DESIGN_SYSTEM.md`):
   sem hex, sem `p-6`/`rounded-lg`/`bg-blue-500`.
6. Server state sempre via TanStack Query (`src/componentes/hooks.ts`).
7. Antes de entregar: `npm run build` (tipos + build) e `npm run lint` sem avisos novos.

## Mapa

| Caminho | O que é |
|---|---|
| `src/paginas/` | Telas (Início, Jobs, Resultados) e `registro.ts` |
| `src/componentes/` | Peças reutilizáveis e hooks de dados |
| `src/infra/api/` | `client.ts` (fetch), `operacao.ts` (cliente tipado), `esquema.gen.ts` (gerado) |
| `src/shadcn/`, `src/index.css` | Primitives e tokens (vindos do fems-ui) |
| `src/features/` | Telas do FEMS, fora do menu até a fase 10.3 |
