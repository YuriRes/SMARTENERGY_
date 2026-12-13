# Design System — fems-web

Tokens implementados em [`src/index.css`](./src/index.css) via Tailwind v4 (`@theme inline`).
Cores em `:root` (light) e `.dark` (dark) — os utilitários respondem ao tema automaticamente
(o `.dark` é aplicado no `<html>` por `useThemeStore` + efeito em `AppLayout`).

Regra de uso: **sempre tokens semânticos** (ver [`.designrules`](./.designrules)). Sem hex,
sem `p-6`/`rounded-lg`/`bg-blue-500`.

## Cores → utilitários

Cada token gera `bg-*`, `text-*`, `border-*` (e opacidade `/90`, `/40`, …).

| Família | Utilitários |
|---|---|
| Primary | `primary-primary`, `primary-on-primary`, `primary-container`, `primary-on-container` |
| Secondary | `secondary-secondary`, `secondary-on-secondary`, `secondary-container`, `secondary-on-container` |
| Error | `error-error`, `error-on-error`, `error-container`, `error-on-container` |
| Warning | `warning-warning`, `warning-on-warning`, `warning-container`, `warning-on-container` |
| Success | `success-success`, `success-on-success`, `success-container`, `success-on-container` |
| Premium | `premium-premium`, `premium-on-premium`, `premium-container`, `premium-on-container`, `premium-inverse` |
| Neutral | `neutral-neutral`, `neutral-on-neutral`, `neutral-container`, `neutral-on-neutral-container` |
| Surface | `surface-surface`, `surface-on-surface`, `surface-on-surface-variant`, `surface-surface-dim`, `surface-surface-bright`, `surface-surface-container-lowest…highest` |
| UI | `ui-background`, `ui-on-background`, `ui-outline` |

Ex.: `bg-primary-primary text-primary-on-primary`, `bg-surface-surface-container-highest`,
`border-ui-outline/70`, `text-error-error`.

## Espaçamento — `sizes-*` (`p-`, `m-`, `gap-`, `h-`, `w-`, `px-`, …)

| Token | Valor |
|---|---|
| `sizes-nano` | 4px |
| `sizes-micro` | 8px |
| `sizes-mini` | 12px |
| `sizes-base` | 16px |
| `sizes-large` | 24px |
| `sizes-huge` | 32px |
| `sizes-giant` | 40px |

Ex.: `p-sizes-large`, `gap-sizes-base`, `h-sizes-giant`.

## Raio — `radius-*` (`rounded-*`)

`radius-sm` 4px · `radius-md` 8px · `radius-lg` 12px · `radius-xl` 16px · `radius-full` 9999px.
Ex.: `rounded-radius-lg`.

## Tipografia (Roboto) — `text-*` (font-size)

`text-title` 96 · `text-subtitle` 64 · `text-h1` 48 · `text-h2` 32 · `text-h3` 24 · `text-h4` 20 ·
`text-h5` 18 · `text-body-p` 16 · `text-span-lg` 14 · `text-span` 12 · `text-span-micro` 10 (px).

> Cor e tamanho compartilham o prefixo `text-`, mas não colidem: `text-h4` (tamanho) e
> `text-primary-primary` (cor) podem ser combinados na mesma classe.

## Sombras — `shadow-level-*`

`shadow-level-1` … `shadow-level-5` (elevação crescente). Cards usam `shadow-level-2`;
modais `shadow-level-5`.

## Observação de escopo

O `.designrules` (fornecido) inclui padrões específicos do projeto de origem (tabela de
cashflow, dual-sidebar com AI chat, `mask-concave-*`) que **não se aplicam ao FEMS** e não
foram implementados aqui. As seções de cor/tipografia/espaçamento/raio e os padrões de
card/botão/badge são as que valem para este frontend.
