---
name: fechar-etapa
description: Fecha uma etapa do SmartEnergy - escreve o relatório no arquivo da etapa, roda a auditoria (testes, smoke run, vulture, deptry) e atualiza roadmap e CHANGELOG. Use antes de pedir o merge do PR da etapa.
---

# Fechar uma etapa

1. Rode os testes: `PYTHONPATH=src python -m pytest tests -m "not slow"`. Anote o resultado.
2. Rode o smoke run (treino curto + avaliação) descrito no plano da etapa e anote os números.
3. Auditoria:
   - `vulture src --min-confidence 80` (código morto)
   - `deptry .` (dependências sem uso ou faltando)
   - Compare o diff do branch com o escopo do plano: **algo foi feito além do plano?**
     Se sim, justifique ou remova.
4. Preencha a seção **Relatório** de `docs/plano/etapa-NN-*.md`: o que mudou, desvios,
   resultados, auditoria e pendências.
5. Atualize o status em `docs/plano/roadmap.md` e uma entrada curta no `CHANGELOG.md`.
6. Confira se a documentação afetada foi atualizada no mesmo PR.
7. Antes do PR: `/simplify` e `/code-review` (e `/security-review` se mexeu no MCP ou na rede).
   Preencha o modelo de PR com o resultado do smoke run.
