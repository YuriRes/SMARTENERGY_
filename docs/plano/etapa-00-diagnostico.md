# Etapa 0: diagnóstico do código importado

> Relatório só de leitura, feito em 07/12/2026 sobre a `main` importada
> (mcp-smartenergy `635e8cb` + merge do SA). Segue o roteiro proposto pelo Yuri,
> atualizado com as decisões de 07/12 (FEMS intacto, visão de bancada de pesquisa).
> **[lido]** = verificado no código ou executado; **[inferido]** = conclusão minha.

## Resumo executivo

1. O núcleo funciona: **191 testes passam, 1 falha** (`test_treino_converge`), 1 lento fica fora. [lido]
2. **Favorecimento na avaliação:** o pipeline principal (`main.py`) escolhe o checkpoint
   e reporta o resultado **nos mesmos dias**. Só o protocolo da Tabela II separa
   teste (out–dez). Nenhum caminho tem conjunto de validação separado. [lido]
3. **"Dados reais da Fazenda Buritis" não são reais** (confirmado pelo Pedro em 07/12/2026: a planilha v8 é simulada e vem do FEMS): a planilha v8 é
   um modelo paramétrico (catálogo de equipamentos × perfis horários, fórmulas
   `SUMPRODUCT`), e as fazendas dela são FAZ-001 Boa Vista e FAZ-002 São Pedro. O nome
   "Buritis" aparece só no texto. [lido + confirmado]
4. **Camadas invertidas:** `environment.py` importa `AgenteFinanceiro` de `agents.py`
   (a física depende de um agente). [lido]
5. **Avaliação duplicada:** 8 funções `rodar_*` quase iguais em `evaluation.py`; o SA
   e os braços LLM têm laços próprios nos scripts. [lido]
6. **Pacote não instala:** `pyproject.toml` aponta para um build-backend inexistente
   (`setuptools.backends.legacy:build`); tudo roda com `sys.path`/`PYTHONPATH=src`. [lido]
7. **Estilo:** 210 avisos do ruff e 31 arquivos fora do formato; cobertura de
   docstrings de 61,8%. [lido]
8. **Três dashboards** com tecnologias diferentes (Tkinter, Dash, Streamlit). [lido]

## 1. Mapa do código

Linhas e dependências internas de cada módulo de `src/smarty_energy` [lido].

### Núcleo

| Módulo | Linhas | Depende de | Papel |
|---|---:|---|---|
| `config.py` | 173 | — | `CONFIG` global (dicionário mutável), caminhos, fonte de dados por variável de ambiente |
| `battery.py` | 117 | — | Física da bateria (SoC, eficiência, limites) |
| `environment.py` | 508 | agents, battery, config | `FazendaEnergyEnv`: simulação horária e restrições |
| `agents.py` | 530 | config, environment*, training* | Agentes IQL, heurístico, sem agente, `AgenteFinanceiro`, `IQLSystem` (*import local) |
| `training.py` | 287 | agents, config, environment | Laço de treino com seleção do melhor checkpoint |
| `evaluation.py` | 223 | agents, config, environment | Execução por dia/mês, resumo, cenários |
| `metrics.py` | 135 | config | Métricas do plano de testes |
| `data_loader.py` | 194 | config | FEMS (padrão) ou planilha v8 (Sheets/Excel) |
| `runs.py` | 386 | agents, config, environment, evaluation | Persistência de runs em `outputs/runs/` |
| `simulated_annealing.py` | 982 | config, environment, evaluation | SA offline (referência da Tabela II) |

### Periferia

| Módulo | Linhas | Papel |
|---|---:|---|
| `mcp/server.py` | 1.601 | ~25 ferramentas MCP; detém estado global (dataset, Q-tables, tracker) |
| `mcp/tracker.py` | 405 | Métricas por passo/episódio do servidor |
| `mcp/judge_core.py` | 218 | Laço do LLM-juiz |
| `mcp/experiments.py` | 181 | Comparação RL padrão × RL+LLM |
| `mcp/dashboard/*` | ~2.300 | Dashboard Streamlit (8 páginas) |
| `mcp_server.py` + `llm_policy.py` | 378 | LLM como controlador (benchmark) |
| `benchmark.py` | 303 | RL × LLM |
| `visualization.py` | 1.422 | Figuras do pipeline |
| `dashboard.py` / `dashboard_web.py` | 427 / 952 | Dashboards Tkinter e Dash |
| `scripts/protocolo/*` | — | Protocolo da Tabela II (controladores, SA, braços MCP v1/v2) |

**Problemas de dependência** [lido]: `environment.py:35` importa `AgenteFinanceiro` de
`agents.py`; `agents.py:314` e `agents.py:464` importam `environment` e `training`
dentro de funções para contornar o ciclo.

## 2. Como rodar

- Instalação: `pip install -r requirements.txt`. `pip install -e .` **falha** (build-backend inválido). [lido]
- Testes: `PYTHONPATH=src python -m pytest tests -m "not slow"` → 191 ok, 1 falha, ~26 s. [lido]
- Pipeline: `python main.py` (treina 100.000 episódios por padrão e abre o dashboard). [lido]
- Tabela II: `scripts/protocolo/*` → `agregar.py` reproduz a tabela a partir de `outputs/protocolo/*.json` (conferido: SA = R$ 68,99/dia). [lido]
- Servidor MCP: `python server.py` (HTTP) ou `--stdio`. [lido, não executado]
- Spark/vLLM: fora do escopo deste diagnóstico, por decisão do Pedro.

## 3. Inventário da documentação

| Arquivo | Destino proposto |
|---|---|
| `README.md` | Reescrever (etapa de docs): números e "dados reais" desatualizados |
| `CONTEXT.md` | Absorver em `docs/explicacao/` e `AGENTS.md`; depois `docs/arquivo/` |
| `docs/index.md`, `instalacao.md`, `execucao.md`, `execucao-mcp.md` | `docs/guias/` e `docs/tutoriais/` (revisar) |
| `docs/arquitetura.md`, `componentes.md`, `dados.md`, `mcp.md` | `docs/explicacao/` (revisar) |
| `docs/configuracao.md` | `docs/referencia/` |
| `docs/arquitetura-dissertacao-compilado.md`, `docs/arquitetura-agentes-dissertacao.md` | `docs/arquivo/` (**feito na fundação**) |
| `documentos/*.docx` (MAS de 9 agentes, não implementado) | `docs/arquivo/` (**feito na fundação**) |
| `relatos/*.md`, `relatos/*.pdf` | `docs/experimentos/` (os que sustentam resultados) ou `docs/arquivo/` |
| `notebooks/smartenergy_mas_poc.ipynb` | `docs/arquivo/` ou apagar (PoC superada) |
| `docs/retype.json`, `package*.json` | Substituir por MkDocs (etapa de docs) |

## 4. Inconsistências

- **Episódios:** `config.py:39` usa 100.000; o README fala em 20 mil (5 seeds); `docs/arquitetura-dissertacao-compilado.md:578` fala em 50.000. [lido]
- **Base de dados:** README e CONTEXT dizem "dados reais da Fazenda Buritis, jan/2025"; o padrão desde 27/08 é o FEMS sintético (`config.py:15-23`), e a planilha v8 é paramétrica (ver resumo, item 3). [lido + inferido]
- **Fixture `dados_reais`** (`tests/conftest.py:75`): o nome diz "base real", mas carrega o FEMS sintético por padrão. [lido]
- **Licença:** o README exibe um selo MIT, mas não há arquivo `LICENSE`. [lido]
- **Dependências:** `pytest` está nas dependências de produção; `openpyxl` é usado indiretamente pelo pandas (falso positivo do deptry). [lido]
- **Artefatos binários versionados:** `outputs/models/*.pkl` (4,7 MB), PDFs em `relatos/`. [lido]
- **Segredos/caminhos pessoais:** nenhum encontrado. `relatos/auditoria_base_v8.md:3` cita o início de um `SHEET_ID`, truncado. [lido]

## 5. Estado dos testes

- 191 passam, 1 falha: `test_treino_converge` (variação de 5,14% contra limite de 5%; calibrado em 24/08, antes das mudanças de recompensa de setembro). [lido; causa inferida]
- Pulos condicionais: `tests/conftest.py:87-89` e `tests/test_fems_dataset_integridade.py:18` pulam se a base não existir (não pulam hoje). [lido]
- Mocks: `tests/mcp/test_fisica_unificada.py:32` troca `carregar_dados` por um dia falso; também em `test_tools`, `test_experiments`, `test_switch_dataset`, `test_runs`. Os que tocam a física usam dados falsos em vez de dados pequenos reais. [lido]
- FEMS copiado: 68 testes passam em `tests/fems`. [lido]

## 6. Risco de favorecimento

| Caminho | Treino | Seleção do checkpoint | Resultado reportado em | Situação |
|---|---|---|---|---|
| `main.py:163` | todos os dias | os mesmos dias (`training.py:135`) | os mesmos dias | **favorecido** |
| `scripts/avaliar_despacho_bateria.py:50` | todos | os mesmos | os mesmos | **favorecido** |
| Servidor MCP (`agents.py:474`) | todos (1 mês) | `dias[::3]`, contido no treino | o mesmo mês | **favorecido** |
| Tabela II (`scripts/protocolo/avaliar_controladores.py:68`) | jan–set | `treino[::3]`, contido no treino | out–dez (92 dias) | honesto no teste; sem validação separada |

Proposta: ADR com divisão fixa treino/validação/teste por meses, usada por todos os
caminhos (etapas 1 e 3 do roadmap).

## 7. Código possivelmente desnecessário

- Imports sem uso: `benchmark.py:31`, `llm_policy.py:29` (`field`). [lido, vulture]
- Três dashboards com sobreposição (Tkinter, Dash, Streamlit): consolidar na etapa do dashboard. [inferido]
- `mcp_server.py` (servidor de benchmark) e `mcp/server.py` (servidor do juiz): dois servidores MCP; avaliar unificação. [inferido]
- `scripts/protocolo/braco_mcp.py` e `braco_mcp_v2.py`; `avaliar_sa.py` (stub "PENDENTE") convive com `braco_sa.py` (funcional). [lido]
- `notebooks/` (PoC antiga). [inferido]

## Perguntas em aberto

1. ~~A planilha v8 contém medições reais da Fazenda Buritis ou é o modelo paramétrico do FEMS?~~ Respondida (07/12/2026): é simulada, vem do FEMS.
2. O `AgenteFinanceiro` (índice de stress) é parte da física ou um agente? Define a correção do ciclo de dependência.
3. Qual dos três dashboards serve de base para o dashboard ampliado?
