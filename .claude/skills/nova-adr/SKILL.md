---
name: nova-adr
description: Registra uma decisão de arquitetura ou de método como ADR em docs/decisoes no formato MADR. Use quando uma decisão muda física, recompensa, dados, contratos ou regras.
---

# Registrar uma decisão (ADR)

1. Veja o maior número em `docs/decisoes/` e use o próximo (4 dígitos).
2. Copie `docs/_modelos/adr.md` para `docs/decisoes/NNNN-titulo-em-kebab-case.md`.
3. Preencha contexto (com arquivo e linha quando for código), fatores, pelo menos duas
   opções reais, decisão e consequências. Separe fatos de hipóteses.
4. Status inicial: `proposta`. Só uma pessoa muda para `aceita`.
5. Se substitui outra ADR, marque a antiga como `substituída por ADR-NNNN`. Nunca apague ADR.
6. Adicione a linha na tabela de `docs/decisoes/README.md`.
7. Decisão de método (recompensa, hiperparâmetros, baselines) deve ser escrita de
   forma que possa virar texto da seção de metodologia de um artigo.
