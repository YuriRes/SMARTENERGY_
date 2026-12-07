---
status: proposta
data: 2026-12-07
decisores: [Pedro, Yuri]
---

# ADR-0004: Divisão fixa treino/validação/teste por meses

## Contexto

O diagnóstico (etapa 0, seção 6) mostrou que a seleção do checkpoint acontece nos
mesmos dias do treino em todos os caminhos, e que o pipeline principal
(`main.py:163`) e o servidor MCP (`agents.py:474`) reportam o resultado nos mesmos
dias em que treinam. Só o protocolo da Tabela II separa um teste (out–dez, 92 dias,
`scripts/protocolo/comum.py:29`), mas escolhe o checkpoint em `treino[::3]`, um
subconjunto do próprio treino.

O rascunho do artigo ICIT já descrevia uma divisão 243/30/92 dias, que não existia
no código.

## Fatores da decisão

- Avaliação honesta (ADR-0001, regra 2): teste só na avaliação final.
- Manter comparável a Tabela II já publicada (mesmo conjunto de teste).
- Sazonalidade: a divisão por meses inteiros evita que dias vizinhos e quase iguais
  caiam em conjuntos diferentes.

## Opções consideradas

1. Manter `treino[::3]` como seleção (vazamento treino → seleção continua).
2. Sorteio aleatório de dias (mistura dias vizinhos; quebra a comparação com a Tabela II).
3. **Meses inteiros: treino jan–ago (243 dias), validação set (30), teste out–dez (92).**
4. Validação cruzada por estação (mais cara; fica para estudos específicos).

## Decisão

Opção 3, com o nome `fems-2025-mensal`, para a base FEMS de 2025:

| Conjunto | Meses | Dias |
|---|---|---:|
| treino | jan–ago | 243 |
| validação | set | 30 |
| teste | out–dez | 92 |

- O checkpoint é escolhido **só** na validação.
- O teste é usado uma única vez por experimento, na avaliação final.
- Outras divisões podem ser criadas com nome próprio, sempre por ADR.

## Consequências

- A implementação (divisões nomeadas e escolhidas pela config) entra na etapa 5 (dados).
  Até lá, o código continua como está, e este problema segue listado no diagnóstico.
- Os resultados de agentes da Tabela II mudam quando a seleção passar para setembro
  (o caso base e as regras não mudam, porque não treinam). Os novos números precisam
  de página em `docs/experimentos/` e não substituem os já publicados sem registro.
- O `main.py` e o servidor MCP passam a usar a mesma divisão.
