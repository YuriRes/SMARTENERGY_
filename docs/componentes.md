---
label: Componentes
icon: code-square
order: 60
---

# Componentes

O código-fonte vive em `src/smarty_energy/`.

```text
src/smarty_energy/
├── config.py        — Hiperparâmetros, pesos do reward, limites físicos
├── data_loader.py   — Base v8 (Sheets ou Excel) → DataFrames diários + metadados
├── agents.py        — AgenteQL, heurístico, sem-agente
├── financeiro.py    — AgenteFinanceiro (créditos e índice de estresse do ambiente)
├── sistema.py       — IQLSystem (orquestra os 3 agentes; usado pelo MCP)
├── environment.py   — FazendaEnergyEnv (simulador: estado → ações → reward)
├── training.py      — Loop IQL com early stopping (save-best)
├── evaluation.py    — Execução por dia, métricas mensais, cenários, `avaliar_politica`
├── metrics.py       — Métricas primárias do plano de testes (4.1/4.2)
├── runs.py          — Versionamento de treinos em outputs/runs/
├── benchmark.py     — RL × LLM: qualidade da decisão vs custo operacional
├── llm_policy.py    — Política de controle por LLM (tool-use)
├── mcp_server.py    — Servidor MCP mínimo do braço "LLM-via-MCP" do benchmark
├── visualization.py — Figuras do pipeline (outputs/plots/)
├── dashboard.py     — Dashboard Tkinter
├── dashboard_web.py — Dashboard web (Dash/Plotly)
└── mcp/             — Camada de serviço (ver "Servidor MCP")
    ├── server.py    — 41 ferramentas para o LLM-juiz
    ├── esquema.py   — Conteúdo da tool `describe_schema`
    ├── tracker.py   — Métricas por passo/episódio
    └── dashboard/   — Cliente Streamlit
```

## Resumo de cada módulo

- **`config.py`** — fonte única de verdade dos parâmetros, incluindo os espaços
  de ação e o helper `ajustar_decay` (reescala o decaimento de ε para treinos
  curtos). Veja [Configuração](configuracao.md).
- **`data_loader.py`** — converte a planilha em uma lista de DataFrames (um por
  dia) e no vetor de tarifa horária; `descrever_base` gera os metadados usados
  pela tool `get_dataset_info`. Veja [Dados de entrada](dados.md).
- **`agents.py`** — `AgenteQL` (ε-greedy hysteretic, com série de TD-error para
  diagnóstico), `AgentesHeuristicos` e `SemAgente` (baselines).
- **`sistema.py`** — `IQLSystem`, que orquestra os três agentes para o servidor MCP.
- **`financeiro.py`** — `AgenteFinanceiro` (índice de estresse e créditos), parte do ambiente.
- **`environment.py`** — simulador determinístico de 24 h: recebe as três ações,
  aplica as restrições HARD e o balanço de energia/bateria e devolve
  `(próximo_estado, reward, done, info)`, onde `info` é o registro horário
  completo.
- **`training.py`** — loop IQL: percorre os dias, atualiza as três Q-tables,
  decai ε e guarda o melhor checkpoint (early stopping). Aceita um `tracker`,
  o que permite ao servidor MCP reusar exatamente o mesmo treino.
- **`evaluation.py`** — roda cada braço nos 31 dias reais, calcula economia e
  dependência da rede, identifica e classifica cenários. `avaliar_politica` é o
  laço único de avaliação usado pelo MCP e pelos baselines.
- **`metrics.py`** — definição operacional única das métricas do TCC
  (autossuficiência, autoconsumo, ciclos de bateria, gap de otimalidade).
- **`runs.py`** — cada treino vira `outputs/runs/<run_id>/` com Q-tables,
  histórico e `meta.json` (incluindo o CONFIG completo, para reprodutibilidade).
- **`visualization.py`** / **`dashboard*.py`** — figuras e as duas interfaces.

## Pontos de entrada

- [`main.py`](execucao.md) — dados → treino → avaliação → visualização → dashboard.
- [`server.py`](execucao-mcp.md) — servidor MCP com as ferramentas do LLM-juiz.
