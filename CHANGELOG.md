# Changelog

Mudanças visíveis por etapa. Formato curto; detalhes em `docs/plano/etapa-NN-*.md`.

## Etapa 1: fundação (em revisão)

- Importa a `main` do mcp-smartenergy com histórico e o simulated annealing (SA) da Tabela II.
- Incorpora o núcleo do FEMS intacto em `src/fems/` (ADR-0002).
- Adiciona regras do projeto (ADR-0001), visão, roadmap e diagnóstico.
- Arquiva documentos obsoletos em `docs/arquivo/`.
- Adiciona `AGENTS.md`, `CLAUDE.md`, CI, modelo de PR, skills e hooks.
- `test_treino_converge` passa a ser falha esperada até a investigação (ADR-0003).
