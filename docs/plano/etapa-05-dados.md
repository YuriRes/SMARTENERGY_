# Etapa 5: dados

> Dono: Pedro. Branch: `etapa-05/dados` (empilhado sobre a etapa 9).
> Executada por um agente a pedido do Pedro em 07/12/2026.

## Plano

### Escopo

| Item | Qual problema resolve? |
|---|---|
| Contrato `FonteDeDados` e base `Base` (dias, tarifa, metadados) em `dados.py` | Trocar de base exigia variáveis de ambiente e ramos dentro de `carregar_dados`. |
| Fonte `fems`: gera os dados na hora com o núcleo copiado do FEMS (`src/fems`) | Integração com o gerador (visão, ADR-0002): outra fazenda ou outro ano sem depender de parquet pronto. |
| Fontes `fems-parquet` (dataset versionado) e `excel` (planilha local, ex.: v8 simulada pelo FEMS, fora do repositório) | As bases atuais, atrás do mesmo contrato. |
| Divisões nomeadas em `divisoes.py`: `fems-2025-mensal` (ADR-0004) e `tabela-ii-icit` (protocolo publicado) | Treino, seleção e teste definidos num lugar só, por nome. |
| `main.py --fonte/--fazenda/--divisao` e seção `[dados]` no TOML | Escolher base e divisão sem mexer em código. Com divisão, o checkpoint é escolhido na validação e o resultado é medido no teste. |
| Rastro do run com divisão, tamanhos dos conjuntos e marca `citavel` | Um run sem divisão (treino = avaliação) fica marcado como não citável. |
| Teste de contrato de dados | Toda fonte entrega 24 linhas por dia com as mesmas colunas; a fonte `fems` reproduz o parquet versionado. |
| `fonte` dos metadados com caminho relativo à raiz | Não gravar caminho pessoal no run (pendência da etapa 3). |

### Fora do escopo

- Servidor MCP e braços MCP com divisão: entram com o laço único da etapa 6.
- Tarifa por data (o contrato ainda é uma curva fixa de 24 h, como hoje).
- Mudar o padrão do `main.py` sem `--divisao`: continua janeiro inteiro (regressão inalterada), só que marcado como não citável.

### Critérios de aceite

- Regressão e contrato MCP inalterados.
- `fems` gerado na hora = `fems-parquet` (FAZ-002, 2025) dia a dia.
- `tabela-ii-icit` reproduz os conjuntos do protocolo (273/92 dias) e `fems-2025-mensal` dá 243/30/92.
- `main.py --divisao fems-2025-mensal` treina em jan–ago, escolhe em set, avalia em out–dez, e grava isso no rastro.

### Riscos

- A ADR-0004 ainda é proposta: a divisão `fems-2025-mensal` fica disponível, mas não vira padrão até ser aceita.

## Relatório

### O que mudou

- `src/smarty_energy/dados.py`: `Base`, contrato `FonteDeDados`, fontes `fems` (gera na hora com
  `src/fems`), `fems-parquet` e `planilha`, registro `FONTES` e `criar_fonte`.
- `src/smarty_energy/divisoes.py`: `fems-2025-mensal` (ADR-0004) e `tabela-ii-icit`; `dividir`.
- `data_loader.py`: a conversão de tabelas virou `dias_de_tabelas_fems` e `dias_de_planilha`
  (mesmo código, agora reutilizável); `caminho_legivel` para a `fonte` dos metadados.
- `config.carregar_secao_dados` (`[dados]` no TOML); `main.py --fonte/--fazenda/--caminho/--divisao`,
  com treino, seleção e avaliação separados e `divisao`/`citavel` no rastro.
- `scripts/protocolo/comum.carregar_split` passa a usar a fonte e a divisão `tabela-ii-icit`.
- **Bug corrigido** (achado no smoke run): o mapa de decisões de `plot_comparacao_dia` quebrava
  quando o agente escolhia a ação 5 (carregar da rede), por falta de cor. Teste em
  `tests/test_visualizacao.py` (falhava antes da correção).
- Contrato de camadas: `dados` e `divisoes` acima de `data_loader`.
- Docs: `docs/dados.md` (aviso com fontes e divisões), `configs/exemplo.toml`, `AGENTS.md`.

### Desvios em relação ao plano

O bug da figura não estava no plano; entrou porque impedia o smoke run da etapa.

### Resultados

- Fonte `fems` gerada na hora = Parquet versionado, dia a dia (diferença máxima 0,0).
- Smoke run: `main.py` com `[dados] fonte = "fems"`, `divisao = "fems-2025-mensal"`, 300 episódios,
  seed 7. Treino 243 dias, seleção 30, teste 92. No teste: sem agente R$ 116,19/dia, regras
  R$ 103,24 (iguais à Tabela II, mesmo conjunto de teste), RL R$ 80,51 (treino curto, só verificação).
  Rastro com `divisao` e `citavel: true`.
- Testes: 285 passaram, 1 `xfail`, 1 lento fora (a suíte rápida passou de ~32 s para ~63 s por causa dos testes de dados, que carregam e geram o ano inteiro). Regressão e contrato MCP inalterados.

### Auditoria

- Algo além do plano? A correção da figura (acima).

### Pendências

- Servidor MCP e braços MCP ainda carregam um mês e selecionam em `dias[::3]` (etapa 6).
- Tarifa por data (o contrato ainda reduz a tarifa a uma curva de 24 h).
- Novos números da Tabela II com a divisão `fems-2025-mensal` (seleção em setembro): rodar como
  experimento citável, com página em `docs/experimentos/`, depois de aceitar a ADR-0004.
