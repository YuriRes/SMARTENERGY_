# Mapa do código

> Gerado por `scripts/gerar_mapa.py` a partir das docstrings. Não edite à mão:
> mude a docstring e rode o script. O CI falha se este arquivo estiver desatualizado.

### `src/smarty_energy/agents.py`

Agentes do sistema SmartEnergy MAS.

- `AgenteQL` (classe): Agente de Q-Learning com política epsilon-greedy.
- `construir_agentes` (função): Instancia os três agentes Q-Learning com os tamanhos de ação padrão.
- `AgentesHeuristicos` (classe): Baseline com regras fixas para comparação com o RL.
- `SemAgente` (classe): Cenário sem gestão nenhuma — a fazenda 'como está hoje'.

### `src/smarty_energy/api/__main__.py`

Sobe o servidor do dashboard.

- `main` (função): (sem docstring)

### `src/smarty_energy/api/app.py`

Servidor do dashboard: HTTP (FastAPI) + MCP na mesma porta, gerados do registro.

- `operacoes_mcp` (função): Operações expostas no MCP: todas menos as de aprovação, que são só pela tela (D7).
- `criar_app` (função): Monta o app. ``com_fila=False`` não liga a thread da fila (testes).

### `src/smarty_energy/battery.py`

Modelo fisico da bateria do ambiente SmartEnergy.

- `BatteryFlow` (classe): Resultado de uma operacao de carga ou descarga.
- `BatteryModel` (classe): Mantem o estado e aplica as restricoes fisicas da bateria.

### `src/smarty_energy/benchmark.py`

Benchmark: política de controle RL puro × LLM-via-MCP (análise de trade-offs).

- `custos_por_dia` (função): Custo de energia (R$) de cada dia — vetor pareável entre braços.
- `rede_por_dia` (função): (sem docstring)
- `wilcoxon_pareado` (função): Teste de Wilcoxon signed-rank para amostras pareadas (a vs b).
- `comparar_metrica_pareada` (função): Compara UMA métrica entre dois braços, pareada por dia (bloco T3).
- `PrecoModelo` (classe): Preço do modelo para estimar R$ de API.
- `custo_api_brl` (função): Converte tokens consumidos em R$ (por mês simulado e por decisão).
- `rodar_benchmark` (função): Roda todos os braços nos 31 dias e monta o relatório de trade-off.
- `imprimir_relatorio` (função): Imprime o relatório de trade-off em formato legível (terminal).

### `src/smarty_energy/config.py`

(sem docstring)

- `Config` (classe): Parâmetros de treino, física, recompensa e operação, com tipos e padrões.
- `carregar_config` (função): Lê um arquivo TOML de experimento e devolve a config completa (padrões + arquivo).
- `carregar_secao_dados` (função): Seção ``[dados]`` do TOML de experimento (fonte, fazenda, caminho, ano, seed, divisao).
- `ajustar_decay` (função): Copia `cfg` para um treino de `n_episodios`, reescalando o decaimento de ε.

### `src/smarty_energy/controladores.py`

Controladores: quem decide as três ações a cada hora.

- `Controlador` (classe): Contrato: decide as ações da hora a partir do ambiente e do estado.
- `ControladorSemAgente` (classe): A fazenda como está hoje: bateria inerte, teto liberal, pivô tardio.
- `ControladorRegras` (classe): Regras fixas (`AgentesHeuristicos`): a referência C1.
- `ControladorRL` (classe): Os três agentes IQL treinados, em modo guloso (sem exploração).
- `ControladorLLM` (classe): Uma política de LLM (`llm_policy.PoliticaLLM` ou compatível, com `agir(est)`).
- `ControladorPlano` (classe): Executa um plano pronto de 24 horas (ex.: o plano do SA, que tem previsão perfeita).

### `src/smarty_energy/dados.py`

Fontes de dados do ambiente: um contrato e as bases disponíveis.

- `Base` (classe): Dados carregados: dias do ambiente, tarifa horária e metadados.
- `FonteDeDados` (classe): Contrato de uma fonte: `carregar()` devolve uma `Base` completa.
- `FonteFEMS` (classe): Gera os dados na hora com o núcleo do FEMS (`src/fems`), sem arquivo intermediário.
- `FonteParquetFEMS` (classe): Dataset Parquet exportado pelo FEMS (ex.: `dados/fems_faz_002`, versionado).
- `FontePlanilha` (classe): Planilha local no formato da base v8 (abas Tarifa, Geracao, Cargas).
- `criar_fonte` (função): Instancia a fonte registrada `nome`; parâmetros vazios ou None ficam no padrão.
- `tabelas_fems` (função): (consumo, geração, fatura) horários do FEMS, no formato do dataset Parquet.
- `simular_fems` (função): Roda o motor do FEMS para uma fazenda (de referência ou cadastrada) com o catálogo padrão.
- `ler_fazenda` (função): Cadastro de uma fazenda: de referência ou de configs/fazendas/<id>.json.

### `src/smarty_energy/dashboard.py`

Dashboard unificado — embute todas as figuras em uma única janela Tk.

- `abrir_dashboard` (função): Abre uma janela única com uma aba por figura + abas interativas.

### `src/smarty_energy/dashboard_web.py`

Dashboard web (Dash/Plotly) — alternativa interativa ao dashboard tkinter.

- `criar_app` (função): (sem docstring)
- `abrir_dashboard_web` (função): Inicia o servidor Dash em localhost.

### `src/smarty_energy/data_loader.py`

(sem docstring)

- `dias_de_tabelas_fems` (função): Converte as tabelas do FEMS (consumo, geração e fatura horárias) em dias do ambiente.
- `carregar_dados` (função): Carrega dados de geração, consumo e tarifa da base nova.
- `dias_de_planilha` (função): Converte as abas Tarifa, Geracao e Cargas da planilha (base v8) em dias do ambiente.
- `caminho_legivel` (função): Caminho relativo à raiz do projeto quando estiver dentro dela (não grava caminho pessoal).
- `descrever_base` (função): Metadados descritivos da base carregada (tool MCP `get_dataset_info`).

### `src/smarty_energy/divisoes.py`

Divisões nomeadas dos dias em treino, validação (seleção do checkpoint) e teste.

- `Divisao` (classe): Meses de cada conjunto. Sem meses de validação, a seleção usa 1 a cada 3 dias do treino.
- `resolver` (função): Nome atual da divisão `nome` (aceita apelidos antigos). Erro se não existir.
- `mes_do_dia` (função): Mês (1–12) de um dia do ambiente, pela coluna `data`.
- `dividir` (função): Separa `dias` nos conjuntos da divisão `nome`, preservando a ordem cronológica.

### `src/smarty_energy/environment.py`

FazendaEnergyEnv — Ambiente de simulação energética da fazenda.

- `FazendaEnergyEnv` (classe): (sem docstring)

### `src/smarty_energy/evaluation.py`

Avaliação: o laço único de simulação e as métricas por dia e por período.

- `cobertura_estados` (função): Fração do espaço de estados discretos visitada no treino (bloco T2).
- `simular_dia` (função): Laço único: simula um dia de 24 h com as decisões de `controlador`.
- `simular_dias` (função): Roda `simular_dia` em todos os dias, na ordem.
- `rodar_sem_agente` (função): Um dia do baseline sem gestão (`ControladorSemAgente`).
- `rodar_heuristico` (função): Um dia das regras (`ControladorRegras`).
- `rodar_rl` (função): Um dia dos agentes RL em modo guloso (`ControladorRL`).
- `rodar_llm` (função): Um dia de uma política de LLM (`ControladorLLM`); métricas em `politica.eventos`.
- `rodar_sem_agente_mes` (função): Vários dias do baseline sem gestão, com SoC propagado.
- `rodar_heuristico_mes` (função): Vários dias das regras, com SoC propagado.
- `rodar_rl_mes` (função): Vários dias dos agentes RL, com SoC propagado.
- `rodar_llm_mes` (função): Vários dias de uma política de LLM, com SoC propagado.
- `resumo_mes` (função): Calcula métricas médias diárias para um mês de simulações.
- `delta_pct` (função): Retorna variação percentual formatada de a para b.
- `identificar_cenarios` (função): Identifica os índices dos três cenários de interesse.
- `classificar_dia` (função): Categoria de um dia usando quartis da geração e do consumo do mês.
- `avaliar_politica` (função): Roda uma política por `n_dias` e devolve as métricas médias diárias.

### `src/smarty_energy/financeiro.py`

Contabilidade de créditos solares e índice de estresse financeiro.

- `AgenteFinanceiro` (classe): Implementa a lógica de monitoramento de custos e créditos solares.

### `src/smarty_energy/llm_policy.py`

Política de controle baseada em LLM (braço "com MCP" do benchmark).

- `RespostaDecisor` (classe): Resultado bruto de um decisor para uma única decisão.
- `EventoDecisao` (classe): Métrica operacional de uma decisão (Eixo 2 do benchmark).
- `acoes_validas` (função): Valida que a tripla está dentro do espaço de ações do ambiente.
- `PoliticaLLM` (classe): Política de controle por LLM, plugável no harness de avaliação.
- `decisor_stub` (função): Decisor offline determinístico (testes/validação sem custo de API).
- `decisor_heuristico_simulado` (função): Decisor que imita o heurístico — útil para checar o caminho 'válido'
- `criar_decisor_anthropic` (função): Decisor que chama a API Anthropic com tool-use (braço 'LLM-direto').

### `src/smarty_energy/mcp/esquema.py`

Esquema descritivo do sistema devolvido pela tool `describe_schema`.

- `montar_esquema` (função): Esquema completo: estado, ações, restrições, reward, tarifa e chaves do tracker.

### `src/smarty_energy/mcp/experiments.py`

Experimentos — snapshots pareados dos 2 braços RL do servidor MCP.

- `novo_exp_id` (função): (sem docstring)
- `caminho` (função): (sem docstring)
- `salvar` (função): Persiste o par de braços e devolve o exp_id.
- `carregar` (função): Restaura o experimento em ``agentes_vivos`` (in-place).
- `avisos_fisica` (função): Divergências entre a física salva no experimento e o CONFIG atual.
- `listar` (função): Metas de todos os experimentos, do mais recente para o mais antigo.
- `mais_recente` (função): (sem docstring)
- `renomear` (função): Troca o label (nome amigável) de um experimento salvo.

### `src/smarty_energy/mcp/judge_core.py`

Loop do LLM-as-a-judge, reutilizável pelo CLI (`judge.py`) e pelo dashboard.

- `run_judge_sync` (função): Wrapper síncrono de `run_judge` (uso no Streamlit e em scripts simples).
- `judge_disponivel` (função): (ok, detalhe): verifica se a API responde com a chave e se o modelo existe.

### `src/smarty_energy/mcp/server.py`

MCP Server — SmartEnergy IQL (3 agentes Q-Learning cooperativos).

- `configure_agents` (função): Atualiza hiperparâmetros dos 3 agentes IQL (sem destruir Q-tables).
- `configure_reward_weights` (função): Ajusta os pesos do reward cooperativo em runtime.
- `train_agents` (função): Treina os 3 agentes IQL com reward cooperativo.
- `train_rl_e_mcp` (função): Treina, num só passo, DUAS políticas independentes com o mesmo nº de
- `evaluate_agents` (função): Avalia o IQL em modo greedy por n_dias percorrendo o dataset.
- `compare_strategies` (função): Compara as 4 estratégias do projeto nos mesmos n_dias do dataset.
- `run_episode` (função): Executa 1 dia completo e retorna o trace hora-a-hora.
- `get_training_metrics` (função): Métricas do último treino: rewards/custos/epsilons + info dos 3 agentes.
- `get_qtables_info` (função): Estatísticas das Q-tables dos 3 agentes IQL.
- `get_td_error_series` (função): Série completa de TD-error (janela rolante de até 5000 updates) de 1 agente.
- `get_learning_curve` (função): Curva de aprendizado (reward e custo por episódio com média móvel).
- `get_eval_metrics` (função): Métricas da última avaliação.
- `get_peak_offpeak_stats` (função): Consumo por carga separado por período tarifário (pico vs fora-pico).
- `get_battery_dispatch_stats` (função): Carga/descarga da bateria por tarifa e motivos de descarga bloqueada.
- `get_stats_por_cenario` (função): Reward/custo médio por cenário climático (NUBLADO/ENSOLARADO/ALTO CONSUMO/EQUILIBRADO).
- `get_hourly_violations` (função): Violações (SOC, PCC, teto) agregadas por hora-do-dia.
- `get_equipment_hourly` (função): Uso médio por hora-do-dia de cada equipamento (kW), agregando dias.
- `get_equipment_stats` (função): KPIs por equipamento (lógica de BI) da última avaliação/comparação.
- `export_all_data` (função): Exporta em um único JSON todos os dados do servidor: dataset, config,
- `identify_scenarios` (função): Índices dos 3 dias extremos do dataset (nublado/ensolarado/alto_consumo).
- `get_dataset_info` (função): Informações sobre o dataset carregado (fazenda, n_dias, range de datas, tarifa).
- `switch_dataset` (função): Troca a fazenda ativa do servidor por um dataset Parquet do FEMS.
- `select_day` (função): Seleciona um dia específico do dataset para get_current_state / step_environment.
- `get_current_state` (função): Estado atual do env (dia selecionado, hora corrente).
- `reset_environment` (função): Reinicia o env (e opcionalmente as Q-tables).
- `get_observation` (função): Observação atual + estado discretizado para um agente externo.
- `step_environment` (função): Avança 1 hora no env atual com as 3 ações fornecidas.
- `get_actions` (função): Ações escolhidas pelos 3 agentes IQL para o estado atual + Q-values.
- `save_qtables` (função): Salva as 3 Q-tables do treino atual.
- `load_qtables` (função): Carrega Q-tables salvas.
- `get_financeiro_state` (função): Estado atual do AgenteFinanceiro do env: saldo de créditos + estresse atual.
- `snapshot_policy` (função): Congela a política IQL atual (cópia das Q-tables) sob um nome.
- `carregar_rl_padrao` (função): Define o braço 'RL padrão' a partir de um run treinado (ex.: Smart_Energy).
- `liberar_rl_padrao` (função): Destrava o 'RL padrão' — o próximo train_agents volta a capturá-lo.
- `save_experiment` (função): Salva o estado treinado como um 'modelo' reutilizável (experimento).
- `load_experiment` (função): Restaura um experimento salvo — pula a etapa de treino.
- `list_experiments` (função): Lista os modelos salvos (mais recente primeiro): id, label, episódios,
- `rename_experiment` (função): Renomeia um modelo salvo (troca o label amigável; o exp_id não muda).
- `get_analysis_status` (função): Estado operacional da análise para interfaces: etapas concluídas e próxima ação.
- `health_report` (função): Payload consolidado para um LLM avaliar o sistema:
- `describe_schema` (função): Esquema completo: estado, ações, restrições HARD, reward, tarifa, tracker_keys.
- `main` (função): Sobe o servidor MCP (chamado pelo `server.py` da raiz do projeto).

### `src/smarty_energy/mcp/tracker.py`

(sem docstring)

- `MetricsTracker` (classe): Rastreia todas as métricas de passos e episódios para cada agente.

### `src/smarty_energy/mcp_server.py`

Servidor MCP que expõe o ambiente de energia como ferramentas (braço

- `definir_estado` (função): Publica o estado da hora corrente para a tool ``estado_atual``.
- `ultima_decisao` (função): Devolve a última decisão registrada pelo LLM via ``decidir_controle``.
- `construir_servidor` (função): Constrói o servidor FastMCP com as duas tools (import tardio do SDK).

### `src/smarty_energy/metrics.py`

Métricas primárias de desempenho energético (seção 4.1 do Plano de Testes).

- `metricas_dia` (função): Calcula as métricas primárias (4.1) e operacionais (4.2) de UM dia.
- `resumo_metricas` (função): Média diária de cada métrica sobre um mês de simulações.
- `serie_por_dia` (função): Vetor de uma métrica com um valor por dia — insumo do teste pareado (T3).
- `gap_otimalidade` (função): Gap de otimalidade (4.1): (custo − ref) ÷ ref.

### `src/smarty_energy/rastreio.py`

Rastreabilidade de execuções: de onde veio, com o quê e em que estado do código.

- `nova_seed` (função): Sorteia uma seed (32 bits) para quando o usuário não informa uma.
- `estado_git` (função): Commit atual e se há mudanças não commitadas em arquivos versionados.
- `versoes` (função): Versões do Python e dos pacotes que afetam os resultados.
- `hash_dados` (função): SHA-256 do conteúdo da base (dias na ordem dada + tarifa).
- `coletar_rastreio` (função): Reúne o rastro de uma execução.

### `src/smarty_energy/runs.py`

Versionamento de runs de treinamento.

- `novo_run_id` (função): Gera um run_id por timestamp (ordenável lexicograficamente).
- `caminho_run` (função): (sem docstring)
- `salvar_run` (função): Persiste um treino completo em ``outputs/runs/<run_id>/``.
- `salvar_avaliacao` (função): Grava ``avaliacao.json`` no run: médias diárias de cada controlador no período avaliado.
- `salvar_trace` (função): Grava ``trace_avaliacao.csv.gz``: uma linha por controlador, dia e hora da avaliação.
- `carregar_run` (função): Carrega as Q-tables do run em ``agentes`` e devolve o histórico.
- `verificar_compatibilidade` (função): Valida um run recarregado contra a discretização e a física atuais.
- `ler_historico` (função): Carrega apenas o training_history.pkl do run (sem instanciar agentes).
- `resultados_rl` (função): Carrega um run e roda o RL em todos os dias.
- `listar_run_ids` (função): Run_ids existentes, do mais recente para o mais antigo.
- `listar_runs` (função): Runs disponíveis com metadados e rótulo legível (mais recente 1º).
- `ler_meta` (função): (sem docstring)
- `run_mais_recente` (função): Run padrão: o de ``latest.txt`` se válido, senão o mais novo por id.
- `definir_latest` (função): (sem docstring)
- `migrar_legado` (função): Importa o antigo ``outputs/models/`` como um run, se ainda não houver runs.
- `atualizar_meta` (função): Mescla `campos` no meta.json do run e devolve o meta atualizado.
- `definir_label` (função): Define o rótulo manual (string livre) de um run.
- `definir_favorito` (função): (sem docstring)
- `alternar_favorito` (função): Inverte o status de favorito do run.
- `deletar_run` (função): Remove um run do disco. Se era o `latest`, reaponta para o mais recente.

### `src/smarty_energy/servico/analise.py`

Análises de um run a partir do trace da avaliação (``trace_avaliacao.csv.gz``).

- `ler_trace` (função): (sem docstring)
- `resumo_dias` (função): Um item por dia: data e custo diário de cada controlador.
- `dia` (função): Hora a hora de cada controlador num dia, mais a demanda nominal do dia.
- `maquina` (função): Demanda nominal (dia × hora), perfil horário médio e consumo diário por controlador.

### `src/smarty_energy/servico/configuracoes.py`

Configuração tipada para a tela (plano da etapa 10, D6 e §5).

- `esquema` (função): Um item por parâmetro: nome, tipo, padrão, seção, página e descrição.
- `ler` (função): Valores que o arquivo muda, a seção [dados] e o comentário de cabeçalho.
- `salvar` (função): Valida (nomes e tipos, como o ``main.py``) e grava ``configs/<nome>.toml``.

### `src/smarty_energy/servico/erros.py`

Erros da camada de serviço. Os adaptadores traduzem para HTTP (404/400) e MCP.

- `ErroDeServico` (classe): Base dos erros esperados (mensagem pensada para quem usa o dashboard).
- `NaoEncontrado` (classe): (sem docstring)
- `EntradaInvalida` (classe): (sem docstring)
- `Conflito` (classe): (sem docstring)

### `src/smarty_energy/servico/executor.py`

Executor de um job: roda o comando, grava a saída e o código de saída.

- `main` (função): (sem docstring)

### `src/smarty_energy/servico/exportar.py`

Figuras e tabelas de um run prontas para artigo (gravadas em ``<run>/exportado/``).

- `exportar` (função): Gera as figuras e tabelas possíveis com o que o run tem. Devolve os nomes gerados.

### `src/smarty_energy/servico/fems.py`

Dados e fazendas (FEMS) sem Postgres: catálogo, cadastro, simulação e dataset (D8).

- `catalogo` (função): (sem docstring)
- `simular` (função): SimResult anual do FEMS (cacheado enquanto o cadastro não muda).
- `fazenda` (função): (sem docstring)
- `listar` (função): (sem docstring)
- `criar` (função): Valida contra o catálogo e grava configs/fazendas/<FAZ-NNN>.json.
- `apagar` (função): (sem docstring)
- `resumo` (função): (sem docstring)
- `serie` (função): (sem docstring)
- `gerar_dataset` (função): Grava consumo/geracao/consumo_fatura.parquet em outputs/datasets/<id>_<ano>_<seed>/.

### `src/smarty_energy/servico/jobs.py`

Fila de jobs própria e simples (plano da etapa 10, D5 e D14).

- `listar_configs` (função): Arquivos .toml de ``configs/`` (os que podem ser usados num job).
- `montar_comando` (função): Traduz o pedido num comando. Valida tudo o que vem da tela antes.
- `FilaDeJobs` (classe): Fila de jobs com estado em disco. Uma instância por servidor.

### `src/smarty_energy/servico/llm.py`

Sessões de LLM no dashboard (plano da etapa 10, tela 8): chat e LLM revisora.

- `provedores` (função): Provedores e se estão configurados no .env.
- `ferramentas` (função): Ferramentas em formato neutro: nome, descrição e esquema da entrada.
- `executar_ferramenta` (função): (sem docstring)
- `SessoesLLM` (classe): Sessões gravadas em disco; cada rodada de conversa roda numa thread.

### `src/smarty_energy/servico/modelos.py`

Modelos de entrada e saída das operações (Pydantic).

- `ResumoControlador` (classe): Médias diárias de um controlador no período avaliado.
- `ResumoRun` (classe): (sem docstring)
- `CurvaDeAprendizado` (classe): (sem docstring)
- `DetalheRun` (classe): (sem docstring)
- `ListaRuns` (classe): (sem docstring)
- `EntradaRun` (classe): (sem docstring)
- `EntradaAtualizarRun` (classe): (sem docstring)
- `EntradaDia` (classe): (sem docstring)
- `EntradaMaquina` (classe): (sem docstring)
- `ResumoDia` (classe): (sem docstring)
- `DiasRun` (classe): (sem docstring)
- `DiaRun` (classe): (sem docstring)
- `MaquinaRun` (classe): (sem docstring)
- `ArquivosGerados` (classe): (sem docstring)
- `Ok` (classe): (sem docstring)
- `ParametrosJob` (classe): Parâmetros aceitos pelos jobs. Cada um vira um argumento do ``main.py``.
- `EntradaCriarJob` (classe): (sem docstring)
- `Job` (classe): (sem docstring)
- `ListaJobs` (classe): (sem docstring)
- `EntradaLote` (classe): (sem docstring)
- `EntradaJob` (classe): (sem docstring)
- `EntradaLogJob` (classe): (sem docstring)
- `TrechoLog` (classe): (sem docstring)
- `ParametroConfig` (classe): (sem docstring)
- `EsquemaConfig` (classe): (sem docstring)
- `EntradaConfig` (classe): (sem docstring)
- `ArquivoConfig` (classe): (sem docstring)
- `EntradaSalvarConfig` (classe): (sem docstring)
- `ParametroControlador` (classe): (sem docstring)
- `Controlador` (classe): (sem docstring)
- `ListaControladores` (classe): (sem docstring)
- `InfoDivisao` (classe): Uma divisão treino/validação/teste, com os meses de cada conjunto.
- `OpcoesExperimento` (classe): (sem docstring)
- `EquipamentoFEMS` (classe): (sem docstring)
- `GeradorFEMS` (classe): (sem docstring)
- `TarifaHoraFEMS` (classe): (sem docstring)
- `CatalogoFEMS` (classe): Catálogo padrão do FEMS (só leitura: mudar muda os dados de referência).
- `OverrideFEMS` (classe): (sem docstring)
- `CargaFEMS` (classe): (sem docstring)
- `EntradaFazenda` (classe): (sem docstring)
- `Fazenda` (classe): (sem docstring)
- `ListaFazendas` (classe): (sem docstring)
- `EntradaIdFazenda` (classe): (sem docstring)
- `ResumoMesFEMS` (classe): (sem docstring)
- `ItemRankingFEMS` (classe): (sem docstring)
- `SimulacaoFazenda` (classe): Resultado anual do FEMS para a fazenda: resumo mensal e ranking de equipamentos.
- `EntradaSerieFazenda` (classe): (sem docstring)
- `FaturaHoraFEMS` (classe): (sem docstring)
- `SerieFazenda` (classe): (sem docstring)
- `EntradaDataset` (classe): (sem docstring)
- `Dataset` (classe): Dataset Parquet gerado (mesmo formato de dados/fems_faz_002).
- `EntradaProposta` (classe): Mudança sugerida. Config: `valores` sobre `config_base`, gravada como `config_nome`.
- `Proposta` (classe): (sem docstring)
- `ListaPropostas` (classe): (sem docstring)
- `EntradaIdProposta` (classe): (sem docstring)
- `EntradaRejeitar` (classe): (sem docstring)
- `ProvedorLLM` (classe): (sem docstring)
- `OpcoesLLM` (classe): (sem docstring)
- `EntradaIniciarLLM` (classe): (sem docstring)
- `EventoLLM` (classe): (sem docstring)
- `SessaoLLM` (classe): (sem docstring)
- `ListaSessoesLLM` (classe): (sem docstring)
- `EntradaLerLLM` (classe): (sem docstring)
- `TrechoLLM` (classe): (sem docstring)
- `EntradaMensagemLLM` (classe): (sem docstring)
- `EntradaIdLLM` (classe): (sem docstring)
- `EntradaEsperarJob` (classe): (sem docstring)

### `src/smarty_energy/servico/operacoes.py`

Registro de operações: a "porta única" do plano da etapa 10 (D4).

- `Operacao` (classe): (sem docstring)
- `operacao` (função): Registra a função como operação. Aceita no máximo um parâmetro, ``entrada``.
- `listar_runs` (função): Lista os runs locais (outputs/runs) e arquivados (resultados/runs), do mais novo ao mais antigo.
- `ler_run` (função): Lê um run: metadados, rastreio, avaliação por controlador e curva de aprendizado.
- `atualizar_run` (função): Muda o rótulo e/ou o favorito de um run local.
- `apagar_run` (função): Apaga um run local (outputs/runs). Não mexe em runs arquivados no git.
- `listar_dias_run` (função): Dias da avaliação do run, com o custo diário de cada controlador, e as máquinas disponíveis.
- `explorar_dia` (função): Hora a hora de um dia da avaliação: custo, geração, consumo, SoC, origem da energia e ações.
- `analisar_maquina` (função): Uma máquina na avaliação: demanda nominal dia × hora, perfil horário e consumo diário.
- `exportar_run` (função): Gera figuras (PNG e PDF) e tabelas (CSV e LaTeX) do run para artigo, com origem.json.
- `arquivar_run` (função): Copia as partes leves de um run local para resultados/runs/<run_id>/, para versionar no git.
- `opcoes_experimento` (função): Opções válidas para montar um job: configs de configs/, fontes de dados e divisões.
- `criar_job` (função): Põe um job na fila: treino (main.py), avaliação de um run (main.py --run) ou testes (pytest).
- `criar_lote` (função): Põe na fila um job por seed, com os mesmos parâmetros (ex.: treino com 5 seeds).
- `listar_jobs` (função): Lista os jobs, do mais novo ao mais antigo, com o estado de cada um.
- `ler_log_job` (função): Lê o job e o trecho do log a partir da posição `desde` (para acompanhar ao vivo).
- `cancelar_job` (função): Cancela um job na fila ou em execução (encerra o processo e os filhos).
- `esquema_config` (função): Todos os parâmetros da config tipada (tipo, padrão, seção, descrição) e as chaves de [dados].
- `ler_config` (função): Lê um arquivo de configs/: os parâmetros que ele muda e a seção [dados].
- `salvar_config` (função): Grava configs/<nome>.toml com os parâmetros diferentes do padrão e a seção [dados].
- `listar_controladores` (função): Controladores do registro, com os parâmetros de cada um e se mudam por config ou por código.
- `catalogo_fems` (função): Catálogo padrão do FEMS: equipamentos (com perfil horário), geradores e tarifa Azul.
- `listar_fazendas` (função): Fazendas de referência (FAZ-001, FAZ-002) e as criadas no dashboard, com as cargas instanciadas.
- `ler_fazenda` (função): Cadastro de uma fazenda e as cargas que o FEMS instancia para ela.
- `criar_fazenda` (função): Cria uma fazenda (id FAZ-NNN) em configs/fazendas/; vira fonte de dados `fems` com esse id.
- `apagar_fazenda` (função): Apaga uma fazenda criada no dashboard. As de referência não podem ser apagadas.
- `simular_fazenda` (função): Simula o ano da fazenda no FEMS: resumo mensal (consumo, geração, custo) e ranking de equipamentos.
- `serie_fazenda` (função): Fatura hora a hora de um mês da fazenda no FEMS (consumo, geração, tarifa, custo).
- `gerar_dataset` (função): Gera o dataset Parquet da fazenda em outputs/datasets/ (para a fonte `fems-parquet`).
- `esperar_job` (função): Espera um job terminar (ou o tempo acabar) e devolve o estado. Útil para agentes de IA.
- `criar_proposta` (função): Registra uma proposta de mudança (config ou diff de código) para uma pessoa aprovar.
- `listar_propostas` (função): Propostas, da mais nova à mais antiga, com o estado (pendente, aprovada, rejeitada).
- `aprovar_proposta` (função): Aprova: config vira configs/<nome>.toml; código vira o branch local proposta/<id>.
- `rejeitar_proposta` (função): Rejeita uma proposta pendente, com o motivo. Só pela tela.
- `opcoes_llm` (função): Provedores de LLM (configurados ou não no .env) e o objetivo padrão da revisora.
- `listar_sessoes_llm` (função): Sessões de LLM (chat e revisora), da mais nova à mais antiga.
- `iniciar_llm` (função): Abre uma sessão de LLM (chat ou revisora) e envia a primeira mensagem; responde em segundo plano.
- `enviar_llm` (função): Manda mais uma mensagem numa sessão que já respondeu.
- `ler_llm` (função): Eventos da sessão a partir de `desde` (mensagens, chamadas de ferramenta e resultados).
- `parar_llm` (função): Pede para a sessão parar depois da chamada em andamento.

### `src/smarty_energy/servico/propostas.py`

Propostas de mudança (plano da etapa 10, D7): nada é aplicado em silêncio.

- `Propostas` (classe): (sem docstring)

### `src/smarty_energy/servico/repositorio_runs.py`

Leitura de runs num ponto só (``RepositorioDeRuns``, plano da etapa 10, §4).

- `RepositorioDeRuns` (classe): Lista, lê e edita runs das pastas local e arquivada.

### `src/smarty_energy/simulated_annealing.py`

Recozimento simulado (SA): referência offline com previsão perfeita.

- `valores_por_dimensao` (função): Domínio de cada uma das 3 dimensões da solução.
- `projetar` (função): Ajusta um plano ao domínio corrente (usado nas soluções iniciais).
- `plano_aleatorio` (função): (sem docstring)
- `plano_do_historico` (função): Extrai a matriz de ações efetivamente tomadas num histórico do env.
- `perturbar` (função): Aplica n operadores sorteados e devolve o log para desfazer.
- `desfazer` (função): (sem docstring)
- `DiaRapido` (classe): Visão somente-leitura de um dia, com a interface que o env consome.
- `verificar_adaptador` (função): Confere que DiaRapido produz o MESMO histórico que o DataFrame.
- `rodar_plano` (função): Simula um dia sob um plano fixo. Espelha `evaluation.rodar_rl`.
- `contexto_dia` (função): Fatos do dia que a energia precisa e o histórico não carrega.
- `componentes_energia` (função): Decompõe a energia de um plano nos seus termos, antes dos pesos.
- `energia` (função): Combina os componentes com PESOS_ENERGIA. Menor é melhor.
- `energia_do_plano` (função): Avaliação completa: simula o dia e devolve a energia escalar.
- `calibrar_t0` (função): Temperatura inicial pela taxa de aceitação alvo (Ben-Ameur, 2004).
- `recozer` (função): Recozimento simulado para UM dia. Devolve o melhor plano encontrado.
- `otimizar_dias` (função): Roda o SA em cada dia, em ordem, com multi-start por dia.

### `src/smarty_energy/sistema.py`

Orquestração IQL de alto nível (usada pelo servidor MCP).

- `IQLSystem` (classe): Orquestra os 3 agentes independentes (armazenamento, consumo, gerente).

### `src/smarty_energy/training.py`

Loop de treinamento IQL (Independent Q-Learning) cooperativo.

- `metricas_convergencia` (função): Mede a estabilização de uma série de treino (bloco T2 — convergência).
- `treinar` (função): Treina os três agentes por `cfg['n_episodios']` episódios.

### `src/smarty_energy/visualization.py`

Funções de visualização — todos os plots salvam em outputs/plots/.

- `plot_curvas_aprendizado` (função): Plota reward, custo e (opcional) epsilon ao longo do treinamento.
- `plot_comparacao_dia` (função): Plota comparação detalhada entre heurístico e RL para um dia.
- `plot_cenarios` (função): Plota comparação heurístico vs RL para os três cenários.
- `plot_uso_maquinas` (função): Heatmap (dia × hora) para cada máquina/fonte.
- `plot_visao_mensal` (função): Resumo do mês: custo, rede e bateria por dia.
- `plot_explorar_dia` (função): Desenha painéis detalhados de um dia na Figure fornecida (in-place).
- `plot_comparativo_3vias` (função): Compara três estratégias: Sem Agente (baseline) vs Heurístico vs RL.
- `plot_fonte_energia` (função): Desenha in-place: origem do consumo por hora, para 3 estratégias.
- `plot_maquina_detalhada` (função): Desenha in-place um drill-down para uma máquina selecionada.
- `plot_visao_geral_operacional` (função): Painel BI consolidado de métricas operacionais e de microgrid.
- `plot_comparacao_runs` (função): Sobrepõe as curvas de aprendizado (custo/reward) de dois runs numa Figure.
- `plot_tradeoff_mcp` (função): Gráfico de trade-off do benchmark RL × LLM-via-MCP.
