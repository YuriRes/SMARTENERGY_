# Origem do front (`web/`)

Este front nasceu de uma **cópia do fems-ui**, do André Ribeiro, como decidido no plano da
etapa 10 (D13), do mesmo jeito que `src/fems/` veio do FEMS.

| | |
|---|---|
| Repositório | https://github.com/iamandreribeiro/fems-ui |
| Commit copiado | `be83a8f` ("vite: alvo do proxy da API configuravel via env FEMS_API") |
| Autor | André Ribeiro (membro da equipe) |
| Autorização | André autorizou copiar e integrar (registrado pelo Pedro em 07/12/2026, PR #10) |
| Copiado em | 13/12/2026, fase 10.1 do dashboard |

## O que veio sem mudança

Stack (React 19, Vite, TypeScript, Tailwind v4, TanStack Query/Router, Recharts, Zod),
design system (`src/index.css`, `.designrules`, `DESIGN_SYSTEM.md`), primitives
(`src/shadcn/`), `AppLayout`, `QueryProvider`, `useThemeStore`, `infra/api/client.ts` e as
telas do FEMS em `src/features/` (fazendas e catálogo).

## O que mudou

- `pnpm` → `npm` (`package-lock.json` no lugar de `pnpm-lock.yaml`), por ser o que já vem com o Node.
  Por isso as versões instaladas podem diferir um pouco das do fems-ui.
- `package.json`: nome `smartenergy-web` e script `gerar-cliente`.
- `vite.config.ts`: proxy de `/api` e `/mcp` para o servidor da bancada (porta 8020), no lugar de `/v1` e `/health` do FEMS.
- `infra/router/router.tsx` e `components/layout/AppSidebar.tsx`: rotas e menu montados a partir de `src/paginas/*/pagina.ts`.
- `components/layout/AppHeader.tsx`: títulos.
- `shadcn/lib/utils.ts`: o `cn` registra os tamanhos de fonte do design system no tailwind-merge
  (antes, `text-span` apagava a cor do texto do botão `size="sm"`). Vale levar para o fems-ui.
- `README.md`, `AGENTS.md`, `CLAUDE.md`: reescritos para este repositório.
- Novos: `src/paginas/` (Início, Jobs, Resultados), `src/componentes/`, `src/infra/api/operacao.ts`,
  `src/infra/api/esquema.gen.ts` (gerado) e `openapi.json` (gerado).

## Telas do FEMS (fase 10.3)

`src/features/fazendas` e `src/features/catalogo` falam com as operações da nossa camada de
serviço (`chamar(...)`) em vez da API `/v1/...` do FEMS. Mudanças: `api/` e `hooks/`
reescritos; tipos de leitura vêm de `esquema.gen.ts` (o zod ficou só no formulário);
catálogo só leitura (sem criar/apagar equipamento e gerador; perfil horário em miniatura);
resumo e ranking numa consulta só; série horária pedida por mês; "Baixar dataset" virou
"Gerar dataset" e há o botão "Treinar nesta fazenda"; fazendas de referência não se apagam.

## Trazer melhorias do fems-ui

O repositório do André segue independente. Para trazer algo de lá, compare o arquivo com o
commit acima (`git diff be83a8f..<novo> -- <arquivo>` no clone do fems-ui) e aplique à mão,
registrando aqui o novo commit de referência.
