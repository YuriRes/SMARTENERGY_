---
status: proposta
data: 2026-12-07
decisores: [Pedro, Yuri]
---

# ADR-0005: Critério de convergência do treino em várias seeds

## Contexto

`test_treino_converge` (ADR-0003) treina 3.000 episódios com seed 42 e exige variação
menor que 5% entre as médias das duas últimas janelas de custo por episódio
(`training.py:15`, `metricas_convergencia`). Investigação de 07/12/2026, base FEMS
FAZ-002 jan/2025 (31 dias):

| Episódios | seed 0 | 1 | 2 | 3 | 4 | 42 |
|---:|---:|---:|---:|---:|---:|---:|
| 3.000 | 4,84% | 0,49% | 3,65% | 2,62% | 0,58% | **5,14%** |
| 6.000 | 4,30% | 0,38% | 0,65% | 0,23% | 0,35% | — |

- Alinhar as janelas a múltiplos de 31 dias não resolve (seed 42: 5,44%).
- A curva greedy nos 5 últimos pontos oscila entre ~80 e ~95 R$/dia: o treino
  continua oscilando, como já indicava o comentário de `config.py:39` sobre a deriva
  do IQL com histerese.

Conclusão: o teste não detecta uma regressão; ele depende de qual seed foi usada, e
a seed 42 está na cauda da distribuição.

## Opções consideradas

1. Aumentar a tolerância para 6% (relaxa o teste sem explicar a causa).
2. Trocar a seed (esconde o problema).
3. **Avaliar a mediana de 5 seeds a 3.000 episódios, mantendo o limite de 5%** (mediana atual: 2,62%).
4. 6.000 episódios por seed (todas abaixo de 5%, mas dobra o tempo e ainda depende de uma seed).

## Decisão

Opção 3, recomendada. O teste com 5 seeds leva cerca de 45 s e passa a ser marcado
como `slow`; o teste rápido fica coberto pelos testes de regressão
(`tests/test_regressao.py`). A oscilação da política greedy vira uma pergunta de
pesquisa registrada (não um defeito de teste).

## Consequências

- Remove o `xfail` da ADR-0003, que passa a ser substituída por esta.
- **Não aplicada** até a aprovação: o teste continua `xfail`.
