---
name: nova-etapa
description: Planeja uma etapa do roadmap do SmartEnergy e cria docs/plano/etapa-NN-nome.md antes de qualquer código. Use ao começar uma etapa nova.
---

# Planejar uma etapa

1. Leia `docs/plano/roadmap.md`, `docs/visao.md`, a ADR-0001 e as ADRs ligadas ao tema.
2. Leia o código que a etapa vai tocar e anote o estado atual com arquivo e linha.
3. Faça perguntas à pessoa responsável, **uma rodada de até 3 perguntas por vez**,
   até ficarem claros: escopo, o que fica fora, critérios de aceite e riscos.
   Para cada pergunta, traga sua recomendação.
4. Copie `docs/_modelos/etapa.md` para `docs/plano/etapa-NN-nome.md` (NN com dois dígitos)
   e preencha a parte **Plano**. Cada item do escopo responde "qual problema resolve?".
   Item sem resposta sai do plano.
5. Se a etapa mexe em física, recompensa, estados, ações, divisão de dados ou contrato
   MCP, liste as ADRs necessárias (use a skill `nova-adr`).
6. Atualize o status da etapa em `docs/plano/roadmap.md`.
7. Não escreva código nesta skill. Mostre o plano e espere aprovação.
