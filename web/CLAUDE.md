# CLAUDE.md — fems-web

> Complementa [`AGENTS.md`](./AGENTS.md) (padrões de código) e [`.designrules`](./.designrules)
> (design system). Frontend de visualização do FEMS.

## When

- Bug/feature nas telas: Fazendas, Dashboard da fazenda, Série horária, Catálogo.
- Mudança em tokens de design, primitives, hooks de dados (TanStack Query) ou no client da API.
- Novo endpoint/contrato do backend `../fems` a consumir.

## Do

SPA React que consome a API do FEMS (FastAPI, `http://localhost:8000`) só para visualizar o
que hoje se faz pelo Swagger. Recompute-on-demand: a API devolve JSON; nada é materializado aqui.

- React 19 + Vite + TanStack Query + TanStack Router + Zustand + Tailwind v4 (tokens).
- Design tokens semânticos apenas (`.designrules` veta vibe coding).
- Zod valida respostas (decimal→`coerce.number`) e formulários (`z.number` + `valueAsNumber`).

## Architecture

- Feature-based + Clean Arch leve: `src/features/<feat>/{api,hooks,types,components,pages}`.
- SRP por arquivo; sem `index.ts` de entrypoint.
- `infra/` = client HTTP, router (TanStack), stores (Zustand), providers (React Query).
- `shared/domain.ts` = enums (Porte/Área/…) e formatadores.

## Telas → API

| Tela | Rota SPA | Endpoints |
|---|---|---|
| Fazendas | `/` | `GET/POST/DELETE /v1/fazendas` |
| Dashboard | `/fazendas/$id` | `GET /v1/fazendas/{id}`, `/resumo`, `/ranking-equipamentos` |
| Série horária | `/fazendas/$id/serie` | `GET /v1/fazendas/{id}/simulacao` (8.760 linhas) |
| Catálogo | `/catalogo` | `GET/POST/DELETE /v1/equipamentos`, `/geracoes`; `GET /v1/tarifas` |

## Backend / dev

Proxy do Vite (`/v1`, `/health` → `:8000`) — sem CORS em dev. Subir o backend em `../fems`
antes: `docker compose up -d` → `uv run alembic upgrade head` → `uv run python scripts/seed_catalog.py`
→ `uv run uvicorn fems.main:app --reload`. Depois `pnpm dev` (http://localhost:5173).

## Don't

- Hex/spacing crus; `style` inline ad-hoc.
- Múltiplos componentes por arquivo; `index.ts` como entrypoint.
- Materializar/duplicar a lógica do backend aqui — o motor de simulação vive no `../fems`.
- Alterar o backend a partir deste repo — coordenar no `../fems`.
