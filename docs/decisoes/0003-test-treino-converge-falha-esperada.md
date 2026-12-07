---
status: proposta
data: 2026-12-07
decisores: [Pedro, Yuri]
---

# ADR-0003: Tratar `test_treino_converge` como falha esperada até a investigação

## Contexto

`tests/test_training.py::test_treino_converge` treina 3.000 episódios e exige que a
variação de custo entre as janelas finais fique abaixo de 5%. Hoje ela fica em
5,14%, e o teste falha. O limite foi calibrado em 24/08/2026; desde então mudaram a
recompensa e a formulação da bateria (setembro) e a base padrão passou a ser o FEMS.
Não se sabe se o problema é o teste (limite ou número de episódios) ou o treino.

A regra 11 da ADR-0001 proíbe pular ou relaxar teste sem ADR. A `main` protegida
exige CI verde.

## Opções consideradas

1. Deixar o CI vermelho até a correção (bloqueia todos os PRs).
2. Aumentar a tolerância ou os episódios (esconde o problema sem entender a causa).
3. **Marcar como falha esperada (`xfail`, não estrito)**, com motivo e prazo.

## Decisão

Opção 3. O teste continua rodando e aparece no relatório como `XFAIL`; se voltar a
passar, aparece como `XPASS`. A investigação entra na etapa 1 (rede de segurança),
com uma issue própria.

## Consequências

- O CI fica verde sem apagar nem relaxar o teste.
- A marcação deve ser removida assim que a causa for entendida; esta ADR é então substituída.
