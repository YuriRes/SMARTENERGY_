# Etapa 3: rastreabilidade de runs

> Dono: Pedro. Branch: `etapa-03/rastreabilidade` (empilhado sobre a etapa 2).
> Executada por um agente, sem acompanhamento, na noite de 06–07/12/2026.

## Plano

### Escopo

| Item | Qual problema resolve? |
|---|---|
| Módulo `rastreio` (commit, branch, "sujo", versões, hash dos dados) | Um resultado precisa dizer de onde veio (regra 3 da ADR-0001). |
| `salvar_run` grava o rastro no `meta.json` e as séries em `metricas_episodios.csv` | Runs antigos não guardavam commit, seed nem base; as curvas só existiam em pickle. |
| `main.py --seed` (sorteada e gravada quando omitida) | O treino do `main.py` não usava seed: nenhum run era reproduzível. |
| Log do treino em arquivo dentro do run (`execucao.log`) | O progresso do treino só aparecia no terminal. |
| `print` → `logging` no núcleo (`training`, `data_loader`) | Regra 3: logs estruturados; o servidor MCP em stdio recebia texto no canal do protocolo. |
| Rastro nas saídas do protocolo da Tabela II | Os JSON da Tabela II não diziam com que código e base foram gerados. |

### Fora do escopo

Rastro nos braços MCP (`braco_mcp*.py`) e no servidor MCP (`save_qtables`); figuras geradas
a partir dos runs (etapa 8); config tipada (etapa 4).

### Critérios de aceite

- Testes de regressão inalterados.
- Um run do `main.py` grava `meta.json` com seed, hash dos dados, commit e "sujo", mais `metricas_episodios.csv` e `execucao.log`.
- O hash muda com qualquer alteração de valor da base e não muda com uma cópia idêntica.

### Riscos

- A seed sorteada muda o comportamento de quem rodava sem seed: antes era aleatório
  sem registro, agora é aleatório **com** registro (mesma distribuição).

## Relatório

### O que mudou

- `src/smarty_energy/rastreio.py` (novo), `runs.salvar_run(..., rastreio=...)`, `main.py --seed`,
  `execucao.log` no diretório do run, `logging` em `training` e `data_loader`, logs do
  servidor MCP em stderr, rastro em `avaliar_controladores.py` e `braco_sa.py`.
- O `main.py` deixou de dizer "Janeiro 2025 — Fazenda Buritis" para qualquer base:
  agora mostra a fonte real (`descrever_base`).
- `tests/test_rastreio.py`: 3 testes (hash estável e sensível, estado do git, run com rastro e CSV).

### Desvios em relação ao plano

Nenhum.

### Resultados

- Testes: 266 passaram, 1 `xfail`, 1 lento fora. Regressão idêntica.
- Smoke run (`main.py` com 200 episódios, seed 7, sem dashboard): run com `meta.json`
  (seed 7, hash `fdc3336b…`, `sujo: true` porque havia alterações não commitadas),
  `metricas_episodios.csv` e `execucao.log`. Custo greedy R$ 86,87/dia nos 31 dias de janeiro.

### Auditoria

- `vulture`: nada. `deptry`: sem novidades em relação à etapa 2.
- Algo além do plano? Não.

### Pendências

- `fonte_dados` guarda o caminho absoluto da base FEMS (vem de `descrever_base`, e um teste
  do MCP depende disso). Trocar por caminho relativo à raiz junto da etapa 5 (dados).
- Rastro nos braços MCP e no `save_qtables` do servidor.
