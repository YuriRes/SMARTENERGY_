---
name: rodar-experimento
description: Roda um experimento do SmartEnergy com config TOML e seed, confere o rastro do run e registra o resultado citável em docs/experimentos. Use para treinar, avaliar ou comparar controladores e para qualquer número que vá para um artigo ou relatório.
---

# Rodar um experimento

1. Escreva a pergunta em uma frase e o que mudaria a conclusão.
2. Crie `configs/<nome>.toml` só com o que difere do padrão (veja `configs/exemplo.toml`).
   Chave errada ou tipo errado falham no carregamento: não contorne.
3. Rode com seed explícita: `python main.py --config configs/<nome>.toml --seed N`.
   Para a Tabela II, use `scripts/protocolo/` (treino jan–set, teste out–dez).
4. Confira `outputs/runs/<id>/meta.json`: `rastreio` deve ter seed, hash dos dados,
   commit e `sujo: false`. Run com `sujo: true` não é citável: commite e rode de novo.
5. **Avaliação honesta:** diga em que dias o modelo treinou, em que dias o checkpoint foi
   escolhido e em que dias o número foi medido. Se os conjuntos se sobrepõem, o número
   não vai para artigo (ADR-0001, regra de avaliação).
6. Com mais de uma seed, informe média e desvio, nunca a melhor seed.
7. Resultado citável: copie `docs/_modelos/experimento.md` para
   `docs/experimentos/AAAA-MM-DD-<nome>.md` com pergunta, config, dados (hash), seeds,
   commit, comando para reproduzir e resultado. Figuras saem de script versionado.
