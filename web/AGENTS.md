# Agent Instructions — fems-web

Frontend de visualização do **FEMS** (Farm Energy Management System). Consome a API
FastAPI do backend `../fems`. Ao construir/alterar UI, **siga o [`.designrules`](./.designrules)
e o [`DESIGN_SYSTEM.md`](./DESIGN_SYSTEM.md)** — tokens semânticos, sem hex/magic numbers.

## Stack

React 19 + Vite + TypeScript · Tailwind v4 (tokens em `src/index.css`) · shadcn-style
primitives (`src/shadcn/ui`) · TanStack Query (server state) · TanStack Router · Zustand
(estado global de UI) · Zod + React Hook Form · lucide-react · framer-motion · Recharts.

`pnpm` (pinado). Scripts: `pnpm dev`, `pnpm build`, `pnpm lint`.

## Core Principles

1. **Corrija lint antes de entregar.** Nunca commite com `--no-verify`.
2. **Não invente estilos.** Sem hex/spacing/tamanhos crus — só tokens (`bg-primary-primary`,
   `p-sizes-base`, `rounded-radius-lg`, `text-h4`).
3. **Consistência de cor por família** (`primary`, `secondary`, `error`, `warning`, `success`,
   `premium`, `neutral`, `surface`). Não misture famílias em hover/active.
4. **Hierarquia tipográfica**: `text-title` → `text-span-micro`.
5. **Escala de espaçamento** (`sizes-nano` … `sizes-giant`) para margin/padding/gap.
6. **Estética & movimento**: hover/active/focus em todo interativo; transições suaves.

## Coding Standards

1. **SRP**: um componente por arquivo (exceto primitives shadcn, que agrupam subpartes por convenção).
2. **Encapsulamento**: arquivos de um componente ficam juntos.
3. **Nomes**: evite `index.ts` como entrypoint; o arquivo tem o nome do componente.

## Arquitetura — Feature-Based + Clean Arch leve

```
src/
  app/layouts/            # AppLayout (estrutura da aplicação)
  components/             # UI reutilizável (layout/*) — depende de shadcn
  shadcn/ui, shadcn/lib   # primitives + cn()
  infra/                  # api/client, router, stores (Zustand), providers
  shared/                 # domínio compartilhado (enums, formatadores)
  features/<feat>/        # api · hooks (TanStack Query) · types (Zod) · components · pages
```

- **Comece simples, escale quando precisar.** Só crie `domain/` quando houver lógica de negócio real.
- **Server state**: SEMPRE via TanStack Query, em hooks por feature (`features/<feat>/hooks/`).
- **UI global** (tema): Zustand em `infra/stores/`.
- **Validação**: Zod. Respostas da API são parseadas por schema (decimais chegam como string →
  `z.coerce.number()`); formulários usam `z.number()` + `valueAsNumber` no input.
- **Forms**: React Hook Form + `zodResolver`, com os primitives de `src/shadcn/ui`.

## Conexão com o backend

Dev usa **proxy do Vite** (`/v1` e `/health` → `http://localhost:8000`); o `client` chama
caminhos relativos, sem CORS. Suba o backend antes (`../fems`: `docker compose up -d` →
`alembic upgrade head` → `seed_catalog.py` → `uvicorn`).

## A11y & Performance

- HTML semântico, foco visível, alvos de toque ≥ 44px, contraste WCAG AA (via tokens).
- `lucide-react` (tree-shakable); avaliar bundle antes de adicionar dependências; code-split rotas pesadas quando fizer sentido.

## Don't

- Hex/spacing crus — só tokens semânticos.
- `index.ts` como entrypoint de componente; múltiplos componentes por arquivo.
- `style={{ }}` inline ad-hoc pulando tokens.
- Alterar o backend daqui — coordenar no repo `../fems`.
