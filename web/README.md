# fems-web

Frontend de visualização do **FEMS** (Farm Energy Management System). Consome a API do
backend (`../fems`, FastAPI em `http://localhost:8000`) para cadastrar fazendas e visualizar
consumo, geração, custo e ranking de equipamentos — sem depender do Swagger.

## Stack

React 19 · Vite · TypeScript · Tailwind v4 (design tokens) · shadcn-style primitives ·
TanStack Query · TanStack Router · Zustand · Zod + React Hook Form · Recharts · lucide-react.

Convenções: [`AGENTS.md`](./AGENTS.md), [`.designrules`](./.designrules), [`DESIGN_SYSTEM.md`](./DESIGN_SYSTEM.md).

## Rodar

Requer **Node 20+** e **pnpm**. Suba o backend primeiro (no repo `../fems`):

```powershell
docker compose up -d
uv run alembic upgrade head
uv run python scripts/seed_catalog.py
uv run uvicorn fems.main:app --reload
```

Depois, aqui:

```powershell
pnpm install
pnpm dev            # http://localhost:5173
```

O Vite faz **proxy** de `/v1` e `/health` para `http://localhost:8000` (ver `vite.config.ts`),
então não é preciso configurar CORS no backend em desenvolvimento.

| Comando | O quê |
|---|---|
| `pnpm dev` | Servidor de desenvolvimento (HMR) |
| `pnpm build` | Type-check (`tsc -b`) + build de produção |
| `pnpm lint` | oxlint |
| `pnpm preview` | Serve o build |

## Telas

- **Fazendas** (`/`) — lista, cadastro (com overrides opcionais) e exclusão.
- **Dashboard** (`/fazendas/:id`) — resumo mensal (custo Ponta×Fora-Ponta, consumo×geração),
  cargas instanciadas e ranking de equipamentos por área.
- **Série horária** (`/fazendas/:id/serie`) — fatura de 8.760 h, virtualizada, filtrada por mês.
- **Catálogo** (`/catalogo`) — equipamentos e geração (CRUD) e tarifa (visualização).

## Estrutura

```
src/
  app/layouts/        AppLayout
  components/layout/   AppSidebar, AppHeader
  shadcn/ui           primitives (button, card, dialog, table, tabs, …)
  infra/              api/client, router, stores (tema), providers (React Query)
  shared/             domain.ts (enums, formatadores)
  features/
    fazendas/         api · hooks · types (Zod) · components (charts, dialog) · pages
    catalogo/         api · hooks · types · components (abas) · pages
```

## Deploy (opcional)

Para servir o build, aponte `VITE_API_BASE` para a URL da API (ver `.env.example`) e habilite
`CORSMiddleware` no backend `../fems`.
