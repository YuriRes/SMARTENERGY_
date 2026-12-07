# Etapa 9: ferramentas para agentes

> Dono: Pedro. Branch: `etapa-09/ferramentas-agentes` (empilhado sobre a etapa 7).
> Executada por um agente, sem acompanhamento, na noite de 06–07/12/2026.

## Plano

### Escopo

| Item | Qual problema resolve? |
|---|---|
| Mapa do código gerado das docstrings (`scripts/gerar_mapa.py` → `docs/referencia/mapa.md`) e teste que o mantém atualizado | Um agente precisava abrir arquivo por arquivo para se localizar em ~11 mil linhas. |
| `.mcp.json` com o servidor do projeto (stdio) | Usar as 41 tools do simulador numa sessão do Claude Code sem configuração manual. |
| `pyright-lsp` habilitado no projeto + `[tool.pyright]` | Navegação por definição/referências e erros de tipo durante a edição. |
| Hook `SessionStart` (branch, etapa, arquivos a ler) | O agente começava sem saber em que etapa estava. |
| Skills `rodar-experimento`, `mudar-comportamento`, `corrigir-bug` | Transformam as regras de avaliação honesta, ADR antes de mudar comportamento e "bug começa com teste" em passos. |
| Subagentes `revisor-de-etapa` e `auditor-de-avaliacao` | Revisão do PR contra o plano e auditoria de favorecimento com contexto separado e só leitura. |
| `src/smarty_energy/mcp/AGENTS.md` (+ `CLAUDE.md`) | Regras locais do MCP (stdout é o protocolo, contrato travado, estado global). |

### Fora do escopo

Pyright obrigatório no CI (165 erros no modo `basic` hoje; ver relatório); servidor MCP
por HTTP no `.mcp.json` (exige o servidor no ar); skills de pesquisa (LLM revisora do
ambiente), que dependem das etapas 5 e 6.

### Critérios de aceite

- `python scripts/gerar_mapa.py --checar` passa e o teste falha se uma docstring mudar sem regenerar o mapa.
- Um cliente MCP sobe o servidor pelo `.mcp.json`, lista as tools e chama uma delas.
- Testes e regressão inalterados.

### Riscos

- O plugin `pyright-lsp` precisa ser instalado por cada pessoa (uma vez por clone) e o binário
  `pyright` precisa estar no PATH; sem isso o Claude Code só avisa.

## Relatório

### O que mudou

- `scripts/gerar_mapa.py`, `docs/referencia/mapa.md`, `tests/test_mapa.py`.
- `.mcp.json`; `.claude/settings.json` com `enabledPlugins` (`pyright-lsp@claude-plugins-official`)
  e hook `SessionStart` (`.claude/hooks/contexto_sessao.py`).
- `.claude/skills/{rodar-experimento,mudar-comportamento,corrigir-bug}`;
  `.claude/agents/{revisor-de-etapa,auditor-de-avaliacao}.md`.
- `src/smarty_energy/mcp/AGENTS.md` e `CLAUDE.md`; `CLAUDE.md` e `AGENTS.md` da raiz apontam para tudo isso.
- `pyproject.toml`: `[tool.pyright]` e `pyright` no extra `dev`.

### Desvios em relação ao plano

O plano foi escrito depois de começar o mapa (a regra pede antes). Conteúdo não mudou por isso.

### Resultados

- Mapa: 19 itens públicos sem docstring aparecem como "(sem docstring)" (bom alvo para a etapa 8).
- `.mcp.json`: cliente stdio subiu o servidor, listou as tools e `get_dataset_info` respondeu (FEMS, jan/2025).
- `pyright` (basic): 165 erros em 56 arquivos. Metade em `data_loader.py` e nos dashboards
  Streamlit; tipos são `reportArgumentType` (74), `reportAttributeAccessIssue` (34) e imports
  de bibliotecas opcionais não instaladas (32). Linha de base para decidir se entra no CI.
- Testes: 275 passaram, 1 `xfail`, 1 lento fora. Regressão idêntica. `lint-imports` ok.

### Auditoria

- Algo além do plano? Não.

### Pendências

- Decidir se o pyright entra no CI (e em que modo) depois de reduzir os 165 erros.
- Cada pessoa instala o plugin `pyright-lsp` uma vez por clone.
