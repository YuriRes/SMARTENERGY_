# Changelog

Mudanças visíveis por etapa. Formato curto; detalhes em `docs/plano/etapa-NN-*.md`.

## Etapa 10: dashboard, primeira fase (em revisão)

- Servidor da bancada (`python -m smarty_energy.api`, porta 8020): operações da camada de serviço expostas ao mesmo tempo na API (`/api/op/...`) e no MCP (`/mcp/`).
- Fila de jobs (treino, avaliação, testes), um por vez, com log ao vivo e cancelamento; sobrevive ao fechamento do navegador e do servidor.
- Front em `web/` (cópia do fems-ui, ver `web/ORIGEM.md`) com as telas Início, Jobs e Resultados.
- `main.py --sem-dashboard` e `avaliacao.json` em cada run. Guia: `docs/guias/dashboard.md`.
- Divisões renomeadas pela proporção de dias: `67-8-25` (antes `fems-2025-mensal`) e `75-25` (antes `tabela-ii-icit`); nomes antigos seguem aceitos, e a tela mostra os meses de cada conjunto.
- Telas Ambiente, Controladores e Experimentos: config tipada editada na tela e gravada em `configs/`, várias seeds por vez e protocolo da Tabela II pela fila.
- Resultados: explorar dia, máquinas, exportar figuras e tabelas para artigo, arquivar run em `resultados/runs/` e apagar run. `main.py` grava `trace_avaliacao.csv.gz`.
- Dados e fazendas (FEMS sem Postgres): criar fazenda em `configs/fazendas/`, ver o ano simulado, a série horária e o catálogo, gerar dataset Parquet e treinar na fazenda nova.
- Telas LLM (chat e LLM revisora com as operações da bancada como ferramentas; OpenAI-compatível, OpenAI, Anthropic, Gemini) e Propostas (config vira `configs/`, código vira branch local `proposta/<id>`; aprovação só pela tela).

## Etapa 10: plano do dashboard (em revisão)

- Plano do dashboard único (`docs/plano/etapa-10-dashboard.md`): front React a partir do fems-ui, operações expostas por MCP e API, fila de jobs própria, runs arquivados no git. Sem código.

## Etapa 6: controladores (em revisão)

- Contrato `Controlador` e registro por nome; todos os controladores passam pelo mesmo laço (`simular_dia`).
- `CONFIG` só leitura (ADR-0006); o servidor MCP tem config própria e o `main.py` passa a config adiante.

## Etapa 5: dados (em revisão)

- Fontes de dados com um contrato só (`fems` gerado na hora, `fems-parquet`, `planilha`).
- Divisões nomeadas (`fems-2025-mensal`, `tabela-ii-icit`); `main.py --divisao` escolhe o checkpoint na validação e mede no teste.
- Run sem divisão marcado como não citável.
- Corrige a figura do dia que quebrava com a ação "carregar da rede".

## Etapa 9: ferramentas para agentes (em revisão)

- Mapa do código gerado das docstrings (`docs/referencia/mapa.md`), verificado nos testes.
- `.mcp.json` com o servidor do projeto; `pyright-lsp` habilitado; hook de início de sessão.
- Skills `rodar-experimento`, `mudar-comportamento`, `corrigir-bug`; subagentes `revisor-de-etapa` e `auditor-de-avaliacao`.

## Etapa 7: camadas e módulos (em revisão)

- `AgenteFinanceiro` em `financeiro.py`, `IQLSystem` em `sistema.py`, `avaliar_politica` em `evaluation.py`.
- Contrato de camadas verificado por `lint-imports` no CI.
- Teste que trava o contrato das 41 tools MCP.
- Removidos `scripts/protocolo/avaliar_sa.py` (stub) e `AgentesHeuristicos.avaliar`/`SemAgente.avaliar`.

## Etapa 4: config tipada (em revisão)

- Configuração com tipos e validação (`Config`); experimentos em arquivos TOML (`main.py --config`).
- Python mínimo passa a 3.11.

## Etapa 3: rastreabilidade de runs (em revisão)

- Cada run grava seed, hash dos dados, commit, marca de "sujo" e versões; séries por episódio em CSV; log do treino em arquivo.
- `main.py --seed`; logs do núcleo via `logging`.
- Saídas do protocolo da Tabela II com rastro.

## Etapa 2: rede de segurança (em revisão)

- Testes de regressão com os números atuais (ambiente, regras, treino curto, Tabela II).
- Código formatado com ruff; ruff obrigatório no CI.
- `pip install -e .` volta a funcionar.
- Propostas: divisão treino/validação/teste por meses (ADR-0004) e critério de convergência (ADR-0005).

## Etapa 1: fundação (em revisão)

- Importa a `main` do mcp-smartenergy com histórico e o simulated annealing (SA) da Tabela II.
- Incorpora o núcleo do FEMS intacto em `src/fems/` (ADR-0002).
- Adiciona regras do projeto (ADR-0001), visão, roadmap e diagnóstico.
- Arquiva documentos obsoletos em `docs/arquivo/`.
- Adiciona `AGENTS.md`, `CLAUDE.md`, CI, modelo de PR, skills e hooks.
- `test_treino_converge` passa a ser falha esperada até a investigação (ADR-0003).
