# Etapa 10: Dashboard da bancada

> Dono: Pedro. Branches: `etapa-10/plano-dashboard` (plano, empilhado sobre a etapa 6) e
> `etapa-10/dashboard-fase1` (primeira implementação, empilhado sobre o plano).
> **Estado:** plano aprovado pelo Pedro (07/12/2026). Fase 10.0 e parte da 10.1 implementadas
> em 13/12/2026 (ver §12). Como rodar: `docs/guias/dashboard.md`.
> D13 (cópia do fems-ui) confirmada: autorizado copiar e integrar ao dashboard (Pedro, 07/12/2026).
> **Decidido por:** Pedro, em três rodadas de perguntas (07/12/2026).

## 1. Objetivo

Ter **um único dashboard** que seja o controle total da bancada: gerar dados (FEMS),
alterar o ambiente e os controladores, rodar testes, treinos e avaliações,
acompanhar execuções, ver resultados passados e atuais, e usar as LLMs
(chat e LLM revisora). Tudo o que uma pessoa faz na tela, um agente de IA também
consegue fazer pelo MCP.

## 2. Ponto de partida

| Hoje | Tecnologia | Tamanho | Como acessa o código |
|---|---|---|---|
| `dashboard.py` | Tkinter | 427 linhas, 5 abas | importa direto |
| `dashboard_web.py` | Dash | 952 linhas, 4 abas | importa direto (`CONFIG` global) |
| `mcp/dashboard/` | Streamlit | ~2.600 linhas, 8 páginas | cliente MCP |
| fems-ui (André) | React + TS | ~2.300 linhas | API FEMS (FastAPI + Postgres) |

**Decisão:** o novo dashboard é feito do zero. Os três dashboards antigos são
aposentados quando o novo cobrir o que eles fazem (ver §8). Do fems-ui
reaproveitamos a stack, o design system e as telas do FEMS.

**Referência de funcionalidade (decidido 07/12):** o `mcp/dashboard` (Streamlit) é o mais
completo dos três. O novo dashboard não perde nenhuma função dele:

| Página do Streamlit | Onde fica no novo |
|---|---|
| 1 Executar análise | Experimentos (disparar) + Jobs (acompanhar) |
| 2 Visão geral (`health_report`) | Início (resumo) + Resultados (detalhe) |
| 3 Curva de aprendizado | Resultados |
| 4 Trace diário | Resultados (explorar dia) |
| 5 Equipamentos | Resultados (máquina) |
| 5 Chatbot | LLM (chat) |
| 6 LLM-juiz | LLM (revisora) + Propostas |
| 7 Fazendas FEMS | Dados e fazendas |

## 3. Decisões

| # | Decisão |
|---|---|
| D1 | Um dashboard só, web, feito do zero. |
| D2 | Front mantido por toda a equipe (Pedro, Yuri, André). |
| D3 | **Front:** React 19 + TypeScript + Vite, com a stack e o design system do fems-ui (Tailwind v4 com tokens, TanStack Query/Router, Recharts, Zod). |
| D4 | **Uma porta só:** toda ação é uma operação da *camada de serviço* em Python, exposta de duas formas a partir da mesma definição: ferramenta MCP (agentes) e endpoint HTTP (dashboard). O dashboard não calcula nada. |
| D5 | **Jobs longos** (treino, avaliação, testes, LLM) rodam numa fila na máquina onde está o código (PC ou DGX Spark). Status e logs ficam gravados no run. Fechar o navegador não interrompe nada. A Spark é acessada por túnel. |
| D6 | **Configuração versionada:** ambiente, limites, tarifa, recompensa e hiperparâmetros são editados na tela como configuração tipada, salva junto com cada run. |
| D7 | **Mudança de código** (lógica que não cabe em configuração), inclusive a sugerida pela LLM revisora, aparece como **proposta em diff**. Alguém aprova na tela, e ela vira branch e PR. Nada é aplicado em silêncio. |
| D8 | **FEMS sem Postgres:** catálogo, fazendas e geração de dataset são recriados na camada de serviço sobre o núcleo em `src/fems/`, com catálogo e fazendas guardados em arquivos versionados. |
| D9 | **Ordem:** Resultados e Jobs → Ambiente, Controladores e Experimentos → Dados e fazendas → LLM e Propostas. |
| D10 | **Sem login.** Cada pessoa roda a sua instância, local ou na Spark por túnel. Runs de trabalho ficam na pasta local (`outputs/runs/`, fora do git). Runs que valem guardar são arquivados no próprio repositório, só com as partes leves (§4.1). |
| D11 | **LLMs:** qualquer endpoint compatível com a API da OpenAI (como o vLLM da Spark), além de Anthropic e Gemini. O modelo é escolhido na tela e as chaves ficam no `.env`. |
| D12 | **Páginas fáceis de alterar e adicionar** (ver §5). |
| D13 | **Front nasce de uma cópia do fems-ui** (commit `be83a8f`) em `web/`, com `web/ORIGEM.md` (origem, commit, autor, o que foi alterado), como fizemos com `src/fems/`. Vêm a stack, o design system e os componentes; as telas de fazendas e catálogo são adaptadas para a nossa API. O repo do André segue independente. Cópia e integração autorizadas (confirmado pelo Pedro, 07/12/2026). |
| D14 | **Fila de jobs própria e simples** (§4). |
| D15 | **Runs arquivados no GitHub**, só as partes leves (§4.1). |
| D16 | **O `mcp/dashboard` (Streamlit) é a referência de funcionalidade** (§2). |

## 4. Arquitetura

```
            pessoa                          agente de IA (Claude Code, LLM revisora)
              │                                         │
     front React (web/)                           cliente MCP
              │ HTTP + SSE                              │
        ┌─────┴──────────────┐            ┌─────────────┴─────┐
        │ adaptador HTTP     │            │ adaptador MCP     │
        │ (FastAPI)          │            │ (FastMCP)         │
        └─────┬──────────────┘            └─────────────┬─────┘
              └──────────────┬──────────────────────────┘
                     camada de serviço (operações)
                             │
      ┌───────────┬──────────┼────────────┬──────────────┐
   dados/FEMS   ambiente  controladores  experimentos   jobs/runs
```

- **Operação:** uma função Python tipada, com entrada e saída em Pydantic, docstring
  em português e uma marca de efeito (`leitura`, `escrita` ou `job`). Os dois
  adaptadores são gerados a partir de um registro das operações, de modo que uma
  operação nova aparece no MCP e na API sem código extra.
- **Contrato do front:** o cliente TypeScript é gerado do OpenAPI da FastAPI. Quem
  não conhece TS nunca escreve tipo à mão.
- **Eventos ao vivo:** progresso e log de jobs via SSE (`/jobs/{id}/eventos`).
- **Jobs (decidido 07/12):** fila própria e simples, sem dependências. Cada job é um
  processo filho, com estado em `runs/<id>/job.json` e log em arquivo; um job por vez
  em cada máquina; cancelar mata o processo e também é uma operação.
- **Runs:** cada run grava `config.toml` (configuração completa resolvida), versão do
  código (commit + diff sujo), dados usados, métricas, logs e artefatos. Isso é o
  que torna "resultados passados" comparáveis e reprodutíveis.
- **Leitura de runs num ponto só:** um único módulo (`RepositorioDeRuns`) lista, lê e
  apaga runs. Ele lê duas fontes, a pasta local e a pasta arquivada no git (§4.1), e
  mostra de onde veio cada run. Outra fonte no futuro entra só nesse módulo.

### 4.1 Runs arquivados no GitHub (decidido 07/12)

- Pasta versionada `resultados/runs/<run_id>/`. Só entra o que alguém arquiva de
  propósito (operação "arquivar run", na tela e no MCP), não todo run local.
- **Entra (leve, texto quando possível):** `config.toml` resolvida, `meta.json`
  (commit, "sujo", seed, hash dos dados, versões), métricas finais e por controlador,
  resumo por episódio em CSV, Q-tables (~55 KB no total por run; em formato não-pickle,
  ex.: `.npz`, para poder reabrir e reavaliar sem executar pickle de terceiros).
- **Fica de fora:** `training_history.pkl` (~4,7 MB por run, o grosso do tamanho),
  logs completos, figuras (regeneráveis) e qualquer checkpoint pesado.
- **Tamanho estimado:** ~100–300 KB por run arquivado; 100 runs ≈ 10–30 MB.
  Folgado para o GitHub (limite de 100 MB por arquivo; repositório saudável até ~1 GB).
- **LFS** só se algum arquivo grande se mostrar realmente necessário; não entra agora.
- Um teste no CI barra arquivos acima de 1 MB em `resultados/`.
- **Permissões para agentes:** operações `leitura` ficam liberadas. Operações `escrita`
  e `job` ficam liberadas para o MCP. Mudança de código nunca é operação: só vira
  proposta (D7).

## 5. Páginas fáceis de adicionar (D12)

- Cada página é uma pasta em `web/src/paginas/<nome>/` com um `pagina.ts` que exporta
  o nome, o ícone, a rota, a posição no menu e o componente.
- O menu e as rotas são montados a partir dessas pastas (nada de editar uma lista central).
- Componentes reutilizáveis ficam em `web/src/componentes/`: gráfico de série horária,
  tabela de KPIs, seletor de run, formulário gerado do esquema de configuração,
  visualizador de log e visualizador de diff.
- **Formulários gerados do esquema:** as telas de Ambiente e Controladores leem o
  esquema JSON da configuração tipada. Um parâmetro novo no Python aparece na tela
  sem mexer no front.
- Guia `docs/guias/nova-pagina-dashboard.md` + skill para agentes: "criar página".

## 6. Telas (versão 1)

| # | Tela | O que faz |
|---|---|---|
| 1 | Início | jobs rodando, últimos runs, alertas |
| 2 | Dados e fazendas | catálogo (equipamentos, gerações, tarifas), fazendas, gerar dataset, splits (Buritis incluída) |
| 3 | Ambiente | limites (bateria, rede, horários), tarifa, pesos da recompensa |
| 4 | Controladores | IQL, regras, SA, LLM e os hiperparâmetros de cada um |
| 5 | Experimentos | montar e disparar treino, avaliação, comparação e testes |
| 6 | Jobs | fila, progresso, log ao vivo, cancelar |
| 7 | Resultados | runs passados e atuais, comparar lado a lado, explorar dia, máquina, curva de aprendizado, exportar figura e tabela para artigo |
| 8 | LLM | chat sobre a bancada e LLM revisora rodando ao vivo |
| 9 | Propostas | sugestões em diff de configuração ou de código: aprovar ou rejeitar |

## 7. Dependências de outras etapas

| Precisa de | Etapa | Por quê |
|---|---|---|
| Configuração tipada sem `CONFIG` global | 4 (config tipada, feita) | D6 e formulários gerados (§5) |
| Fonte de dados FEMS com adaptador | 5 (dados, em andamento) | D8, tela 2 |
| Contrato `Controlador` + registro por nome; `CONFIG` só leitura | 6 (controladores, feita) | telas 4 e 5 |
| Contrato de camadas, teste do contrato das tools MCP; **dividir `mcp/server.py` e tirar o estado das ~15 globais** (próxima rodada) | 7 (camadas, parcial) | D4 |
| `.mcp.json`, skills e subagentes | 9 (ferramentas para agentes) | guia e skill de nova página |

A etapa 10 pode começar pelo front com dados de runs já existentes (fase 10.1), em
paralelo ao fim das etapas 5 e 6.

## 8. Fases

| Fase | Entrega | Pronto quando |
|---|---|---|
| 10.0 | Esqueleto: `web/` copiado do fems-ui (D13) com `ORIGEM.md`, FastAPI, registro de operações gerando MCP + API, cliente TS gerado, CI (lint, tipos, build) | uma operação de exemplo aparece no MCP e numa página |
| 10.1 | Resultados + Jobs + Início | dá para abrir qualquer run antigo, comparar dois e acompanhar um treino ao vivo; Tkinter e Dash aposentados |
| 10.2 | Ambiente + Controladores + Experimentos | dá para mudar um limite e um hiperparâmetro na tela, rodar e ver o run com a config salva |
| 10.3 | Dados e fazendas | criar fazenda, gerar dataset e treinar nela sem sair do dashboard |
| 10.4 | LLM + Propostas | a LLM revisora roda pela tela, gera uma proposta e a aprovação vira branch; as 8 páginas do Streamlit estão cobertas (§2) e ele é aposentado |

Cada fase é um PR (ou poucos), com o roteiro de teste manual no corpo do PR.

## 9. Riscos

- **TypeScript para quem só usa Python.** Mitigação: cliente gerado, formulários
  gerados do esquema, guia + skill de nova página, componentes prontos.
- **Estado global do servidor MCP atual** (um ambiente só por processo). Mitigação:
  a camada de serviço trabalha por run/sessão, não por variável global (próxima rodada da etapa 7).
- **Jobs de horas na Spark.** Mitigação: fila com estado em disco, retomada após queda.
- **Duplicar o FEMS do André.** Mitigação: só a camada de serviço é nova; o núcleo
  `src/fems/` continua intacto (ver `src/fems/ORIGEM.md`). O front copiado (`web/`)
  diverge do fems-ui com o tempo; `web/ORIGEM.md` registra a base para trazer
  melhorias de lá quando fizer sentido.

## 10. Fora de escopo (por enquanto)

Login e multiusuário, deploy em nuvem, uso por produtores, aplicar código sem aprovação.

## 11. Em aberto

- Futuro: outras fontes de runs além da local e da arquivada (só no `RepositorioDeRuns`).

## 12. Andamento

### 13/12/2026: primeira fase para teste local (`etapa-10/dashboard-fase1`)

Feito, pensado para rodar e testar no PC antes das etapas 7 a 9 terminarem:

- **Camada de serviço mínima** (`src/smarty_energy/servico/`): registro de operações
  (`operacoes.py`, D4), `RepositorioDeRuns` (local + arquivado, §4.1), fila de jobs
  (`jobs.py` + `executor.py`, D5/D14) e modelos Pydantic. 8 operações: `listar_runs`,
  `ler_run`, `atualizar_run`, `opcoes_experimento`, `criar_job`, `listar_jobs`,
  `ler_log_job`, `cancelar_job`.
- **Porta única** (`src/smarty_energy/api/`): FastAPI em `/api/op/<operacao>` e FastMCP em
  `/mcp/`, os dois gerados do registro; o front compilado é servido em `/`.
- **Front** (`web/`): cópia do fems-ui com `ORIGEM.md` (D13), páginas plugáveis por pasta
  (§5), cliente TS gerado do OpenAPI, telas **Início**, **Jobs** e **Resultados**
  (detalhe do run, comparação de até 5 runs, curvas sobrepostas, rótulo e favorito).
- `main.py`: `--sem-dashboard` (usado pelos jobs) e grava `avaliacao.json` no run (médias
  diárias por controlador), que é o que Resultados mostra e compara; tkinter só é importado
  quando o dashboard antigo abre.
- `configs/rapido.toml`: treino curto para testar a fila (não citável).

Diferenças conscientes em relação ao plano, a rever:

- Jobs em `outputs/jobs/<job_id>/` (e não `runs/<id>/job.json`): o `run_id` só existe
  depois que o `main.py` começa; o job guarda o `run_id` que gerou.
- Log ao vivo por leitura incremental a cada segundo (`ler_log_job` com `desde`), não SSE.
  Mais simples, funciona igual pelo MCP; SSE fica para quando fizer falta.
- Operações são todas `POST /api/op/<nome>` (estilo RPC), para que API e MCP tenham
  exatamente a mesma forma.
- `pnpm` trocado por `npm` no front (`web/ORIGEM.md`).

### 13/12/2026: resto da 10.1 (`etapa-10/resultados`)

- `main.py` grava `trace_avaliacao.csv.gz` (hora a hora de cada controlador na avaliação,
  ~90 KB por mês avaliado). Explorar dia e máquinas leem só isso: nada é re-simulado e o
  run arquivado continua explorável. Run antigo sem trace: "Avaliar de novo".
- Operações novas: `listar_dias_run`, `explorar_dia`, `analisar_maquina`, `exportar_run`
  (figuras PNG/PDF, tabela CSV/LaTeX e `origem.json` em `<run>/exportado/`, baixáveis em
  `GET /api/runs/<id>/exportado/<arquivo>`), `arquivar_run` e `apagar_run`.
- Arquivo no git (§4.1): `resultados/runs/<id>/` com meta, avaliação, trace, curva reduzida
  a ≤ 5.000 pontos (`.csv.gz`) e Q-tables em `.npz`. Teste barra arquivo acima de 1 MB.
- Fica para depois: CI do front e aposentar Tkinter e Dash (quando a equipe validar a tela nova).

### 13/12/2026: fase 10.2 (`etapa-10/ambiente-experimentos`)

- `servico/configuracoes.py`: esquema da `Config` (tipo, padrão, seção e descrição tirados
  dos comentários do `config.py`, §5), leitura e gravação de `configs/<nome>.toml` só com o
  que muda, validado como o `main.py`.
- Telas **Ambiente** (física, limites, metas, recompensa e `[dados]`), **Controladores**
  (registro, parâmetros por controlador, hiperparâmetros do IQL no mesmo editor) e
  **Experimentos** (treino com várias seeds, avaliação, testes e protocolo da Tabela II).
  O formulário de novo job saiu de Jobs e foi para Experimentos.
- Operações novas: `esquema_config`, `ler_config`, `salvar_config`, `listar_controladores`,
  `criar_lote`; job `protocolo` (`avaliar_controladores`, `braco_sa`, `agregar`).
- A tarifa não é parâmetro: vem da base (tela Dados e fazendas, fase 10.3). Parâmetros do
  SA e das regras são constantes no código: mudam só por proposta (D7).

### 13/12/2026: fase 10.3 (`etapa-10/dados-fazendas`)

- `servico/fems.py` sobre o núcleo copiado (`src/fems`, intacto): catálogo, cadastro,
  simulação anual (resumo mensal, ranking, série horária) e dataset Parquet, sem Postgres (D8).
- Fazendas novas ficam em `configs/fazendas/<FAZ-NNN>.json` (versionadas; só parâmetros e
  ajustes de equipamento). `dados.ler_fazenda` lê as de referência (FAZ-001, FAZ-002, sem
  mudança de comportamento) e as do arquivo, então a fonte `fems` treina em qualquer uma.
- **Catálogo só leitura.** Mudar um equipamento, gerador ou a tarifa mudaria os dados das
  fazendas de referência e os resultados já citados. Para variar uma fazenda usam-se os
  ajustes (quantidade e potência por equipamento) ao criá-la. Se um dia precisarmos de
  catálogo editável, entra como catálogo alternativo com nome, por ADR.
- Telas do fems-ui (`web/src/features/`) ligadas às operações: Dados e fazendas (lista,
  criar, apagar), painel da fazenda, série horária e catálogo. Botão *Treinar nesta fazenda*
  abre Experimentos com fonte `fems` e a fazenda preenchidas. O registro de páginas ganhou
  `subrotas` (rotas fora do menu).
- Operações novas: `catalogo_fems`, `listar_fazendas`, `ler_fazenda`, `criar_fazenda`,
  `apagar_fazenda`, `simular_fazenda`, `serie_fazenda`, `gerar_dataset`
  (`outputs/datasets/<id>_<ano>_<seed>/`, para a fonte `fems-parquet`).

### 13/12/2026: fase 10.4 (`etapa-10/llm-propostas`)

- `servico/llm.py`: sessões de chat e de LLM revisora em threads do servidor (não na fila,
  para a LLM poder disparar jobs e esperar por eles), gravadas em `outputs/llm/<id>/`.
  Provedores (D11): endpoint compatível com OpenAI (vLLM), OpenAI, Anthropic e Gemini
  (endpoint compatível do Google); chaves e modelos no `.env`.
- Ferramentas da LLM = operações do registro de leitura e de job, mais `esperar_job` e
  `criar_proposta`. Ela não grava config, código nem apaga nada.
- `servico/propostas.py` (D7): proposta de config (valores sobre uma config base; ao aprovar
  vira `configs/<nome>.toml`) ou de código (diff checado com `git apply --check`; ao aprovar
  vira o branch local `proposta/<id>`, commit montado num índice temporário, sem mexer na
  pasta de trabalho; push e PR ficam com a pessoa). Ficam em `outputs/propostas/<id>/`.
- Novo efeito `aprovacao`: `aprovar_proposta` e `rejeitar_proposta` existem na API da tela,
  mas não no MCP nem para a LLM (teste garante).
- Telas **LLM** (nova sessão, lista, conversa ao vivo com as chamadas de ferramenta) e
  **Propostas** (detalhe com tabela de valores ou diff colorido; aprovar ou rejeitar).
- As 8 páginas do Streamlit (§2) estão cobertas. A remoção do `mcp/dashboard` e dos
  dashboards Tkinter e Dash fica para depois de a equipe validar a tela nova (PR próprio).
