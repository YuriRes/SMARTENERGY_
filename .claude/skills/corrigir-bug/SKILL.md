---
name: corrigir-bug
description: Corrige um bug no SmartEnergy começando por um teste que o reproduz, sem relaxar testes existentes. Use quando algo do simulador, do treino, da avaliação ou do MCP se comportar errado.
---

# Corrigir um bug

1. Crie um branch `fix/<descricao-curta>` a partir da `main`.
2. Escreva um teste que reproduz o bug e **falha** hoje. Física sem mocks.
3. Corrija com a menor mudança possível. Rode o teste novo e a suíte rápida.
4. Se a correção muda números de regressão, o bug mudava resultados: siga a skill
   `mudar-comportamento` (ADR curta explicando o erro e o efeito nos números já publicados).
5. Proibido pular, apagar ou relaxar teste existente para a correção passar.
   Se um teste estava errado, isso pede ADR.
6. Commit `fix: ...` em português; diga no PR desde quando o bug existia (commit), se souber,
   e quais resultados publicados ele afeta.
