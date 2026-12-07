# SmartEnergy: instruções para agentes

Bancada de pesquisa para gestão de energia em fazendas irrigadas: simula a fazenda
(solar, eólica, bateria, cargas, tarifa Azul, limite de conexão) e compara
controladores (RL multiagente IQL, regras, SA, LLM) sob a mesma física e os mesmos
dados. Visão completa: `docs/visao.md`. **Regras completas: `docs/decisoes/0001-regras-do-projeto.md`.**

## Antes de começar

1. Leia `docs/plano/roadmap.md` e o arquivo da etapa em que você vai trabalhar (`docs/plano/etapa-NN-*.md`).
2. Leia as ADRs relacionadas ao que vai mexer (`docs/decisoes/`). Para se localizar no código, use `docs/referencia/mapa.md` (gerado das docstrings: `python scripts/gerar_mapa.py`).
3. Trabalhe só no seu branch (`etapa-NN/`, `fix/`, `docs/`, `exp/`), criado a partir da `main`.

## Mapa

| Caminho | O que é |
|---|---|
| `src/smarty_energy/` | Núcleo: `environment.py` (simulador), `battery.py`, `financeiro.py`, `agents.py`, `controladores.py` (contrato e registro), `sistema.py`, `training.py`, `evaluation.py`, `metrics.py`, `config.py`, `dados.py` (fontes), `divisoes.py` (treino/validação/teste), `data_loader.py`, `runs.py`, `simulated_annealing.py` |
| `src/smarty_energy/mcp/` | Servidor MCP (`server.py`), LLM-juiz (`judge_core.py`), dashboard Streamlit. Regras locais em `mcp/AGENTS.md` |
| `src/fems/` | Núcleo do FEMS copiado **intacto** (ADR-0002). Não editar; ver `ORIGEM.md` |
| `scripts/protocolo/` | Protocolo da Tabela II; `agregar.py` monta a tabela |
| `tests/`, `tests/mcp/`, `tests/fems/` | Testes |
| `docs/` | Documentação (Diátaxis), ADRs, plano, experimentos, arquivo |
| `main.py`, `server.py`, `judge.py` | Pipeline offline, servidor MCP, cliente do LLM-juiz |

## Comandos

```bash
pip install -r requirements.txt && pip install -e .
python -m pytest tests -m "not slow"                 # testes rápidos (~35 s)
ruff check . && ruff format --check .                # obrigatórios no CI
lint-imports                                         # contrato de camadas (pyproject.toml)
cd scripts/protocolo && PYTHONPATH=../../src python agregar.py   # Tabela II
```

Testes de regressão (`tests/test_regressao.py`) acusam qualquer mudança de comportamento;
se a mudança for intencional, `python scripts/atualizar_referencias.py` no mesmo PR, com o motivo.

## Regras que mais importam

- **Português** em código, docs, commits, PRs e issues.
- **Código mínimo:** só o que atende a um critério de aceite da etapa.
- **Física controlável só em `src/smarty_energy/`.** O FEMS fornece só dados exógenos.
- **Camadas:** um módulo só importa das camadas abaixo dele (contrato em `pyproject.toml`, verificado por `lint-imports` no CI).
- Mudança em física, recompensa, estados, ações, divisão de dados ou contrato MCP **exige ADR antes do código**.
- **Avaliação honesta:** checkpoint escolhido na validação; teste só na avaliação final. Nunca reporte resultado nos dias usados para treinar ou selecionar.
- **Testes:** bug começa com teste que o reproduz. Proibido pular, apagar ou relaxar teste sem ADR. Física sem mocks.
- **Resultado sem config, dados, seed e commit não existe.** Resultado citável ganha página em `docs/experimentos/`.
- **Docs no mesmo PR** que muda o comportamento. Nenhum `.md` novo fora de `docs/`. Obsoleto vai para `docs/arquivo/` com aviso.
- Commits em Conventional Commits em português (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `exp:`, `chore:`), assunto até 72 caracteres, **sem coautoria de IA**.
- Nunca push na `main`; nunca versionar dados reais, segredos ou caminhos pessoais.
- O que outra pessoa ou sessão precisa saber vai para o repositório (plano, ADR, relatório), não para memória local.

## Exceções temporárias

- `test_treino_converge` é falha esperada (ADR-0003).
