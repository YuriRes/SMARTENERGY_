# Etapa 7: camadas e módulos

> Dono: Pedro. Branch: `etapa-07/camadas` (empilhado sobre a etapa 4).
> Executada por um agente, sem acompanhamento, na noite de 06–07/12/2026.
> Feita antes das etapas 5 e 6 a pedido do Pedro; por isso o escopo foi reduzido
> ao que não será reescrito por elas (ver "Fora do escopo").

## Plano

### Escopo

| Item | Qual problema resolve? |
|---|---|
| `AgenteFinanceiro` → `financeiro.py` | `environment.py` importava de `agents.py`: a física dependia da camada de agentes (diagnóstico, achado 4). |
| `avaliar_politica` → `evaluation.py`; `IQLSystem` → `sistema.py` | `agents.py` importava `environment` e `training` com imports tardios para esconder o ciclo. |
| Contrato de camadas com `import-linter`, no CI | Impedir que a inversão volte. |
| Teste do contrato MCP (`tests/mcp/test_contrato_mcp.py`) | Mudar o contrato MCP exige ADR; faltava um teste que acusasse mudança acidental. |
| `describe_schema` → `mcp/esquema.py` | Tira ~170 linhas de conteúdo estático de `mcp/server.py`. |
| Código morto | `scripts/protocolo/avaliar_sa.py` (stub substituído por `braco_sa.py`), `IQLSystem.decair_epsilon_todos` (sem uso). |

Camadas (de cima para baixo), em `pyproject.toml`:

1. `mcp`, `mcp_server`, `dashboard`, `dashboard_web`, `benchmark`
2. `runs`, `simulated_annealing`, `llm_policy`, `sistema`, `visualization`
3. `training` → `evaluation`
4. `agents`, `environment` (independentes entre si)
5. `battery`, `financeiro`, `metrics`, `data_loader`, `rastreio`
6. `config`

### Fora do escopo

- **Dividir `mcp/server.py` por grupo de tools:** o servidor guarda estado em ~15 variáveis
  globais reatribuídas pelas tools, e os testes recarregam o módulo para isolar esse estado.
  Dividir agora exigiria um objeto de estado; a etapa 6 (contrato `Controlador`, laço único)
  vai reescrever justamente essa parte. Fica para depois da etapa 6, já com o teste do contrato MCP.
- **Dividir `visualization.py` e `dashboard_web.py`:** serão substituídos pelo novo dashboard (etapa 10).
- **Dividir `simulated_annealing.py`:** será adaptado ao contrato `Controlador` na etapa 6.
- **`benchmark.py` / `llm_policy.py` / `mcp_server.py`:** sem uso no pipeline nem na Tabela II,
  mas `llm_policy` e `mcp_server` são usados pelos braços MCP. Decisão da equipe (pendências).

### Critérios de aceite

- Regressão e contrato MCP inalterados; `lint-imports` passa e acusa a inversão antiga se ela voltar.
- Nenhum import tardio para contornar ciclo em `agents.py`.

## Relatório

### O que mudou

- Novos módulos `financeiro.py`, `sistema.py`, `mcp/esquema.py`; `avaliar_politica` em `evaluation.py`.
- `AgentesHeuristicos.avaliar` e `SemAgente.avaliar` removidos: chamavam `avaliar_politica`, o que
  prendia `agents` à avaliação. O servidor MCP chama `avaliar_politica` direto (mesmos argumentos);
  `tests/mcp/test_baselines.py` passou a fazer o mesmo, com as mesmas asserções.
- Imports atualizados em testes e em `scripts/avaliar_despacho_bateria.py`.
- `pyproject.toml`: contrato `[tool.importlinter]`; `import-linter` no extra `dev`; job `camadas` no CI.
- Docs: `AGENTS.md`, `README.md`, `CONTEXT.md`, `docs/componentes.md`.

### Desvios em relação ao plano

O roadmap previa dividir `mcp/server`, `visualization` e `dashboard_web`. Não dividi (motivos acima).
`mcp/server.py` caiu de 1901 para 1733 linhas só com a extração do esquema.

### Resultados

- Testes: 274 passaram, 1 `xfail`, 1 lento fora. Regressão idêntica.
- `lint-imports`: 1 contrato mantido. Teste de controle: um `from .agents import ...` em
  `environment.py` quebra o contrato.
- Contrato MCP: 41 tools, referência gerada a partir do código da etapa 4 e idêntica após a etapa.
- Saída de `describe_schema` idêntica byte a byte antes e depois da extração.

### Auditoria

- `vulture` (confiança ≥ 60%): o restante são falsos positivos (campos da dataclass, callbacks
  do Dash, fixtures) ou código dos dashboards que serão substituídos.
- Algo além do plano? O teste do contrato MCP (necessário para refatorar o servidor com segurança).

### Pendências

- Dividir `mcp/server.py` depois da etapa 6.
- Decidir o destino de `benchmark.py` (sem chamadas no código; só citado no README).
