# Etapa 6: controladores

> Dono: Pedro. Branch: `etapa-06/controladores` (empilhado sobre a etapa 5).
> Executada por um agente a pedido do Pedro em 07/12/2026.

## Plano

### Escopo

| Item | Qual problema resolve? |
|---|---|
| Contrato `Controlador` (`decidir(env, est) -> ações`) e controladores `sem-agente`, `regras`, `rl`, `llm` e `plano` em `controladores.py`, com registro por nome | Cada controlador tinha seu próprio laço de simulação; comparar um controlador novo exigia copiar um `rodar_*`. |
| Laço único `simular_dia` / `simular_dias` em `evaluation.py`; `rodar_*` e `avaliar_politica` passam a usá-lo | 8 funções `rodar_*` quase iguais (diagnóstico); risco de um braço divergir dos outros sem ninguém ver. |
| `cfg` explícito na avaliação (`rodar_*`, `resumo_mes`) | A avaliação lia o `CONFIG` global direto. |
| Fim da mutação do `CONFIG`: o global vira só leitura; o servidor MCP mantém sua própria config (`CFG`), e o `main.py` passa a config do experimento adiante | O servidor MCP e o `main.py --config` mudavam o `CONFIG` do pacote inteiro em tempo de execução. |
| Teste: o plano do SA reproduzido pelo laço único dá o mesmo histórico do SA | Garante que a referência offline usa a mesma física dos outros controladores. |

### Fora do escopo

- Dividir `mcp/server.py` (agora possível, mas é trabalho de camadas; fica para a próxima rodada da etapa 7).
- Seleção do checkpoint no servidor MCP (`dias[::3]`) e divisões no MCP: muda o contrato e os números do MCP; precisa de ADR.
- Remover o nome `CONFIG`: continua como **padrões só de leitura** (é usado como valor padrão em muitas funções).

### Critérios de aceite

- Regressão (números da Tabela II, ambiente, treino curto) e contrato MCP inalterados.
- Nenhum módulo altera o `CONFIG`: tentar alterar gera erro.
- Todos os controladores passam pelo mesmo laço.

### Riscos

- `CONFIG` só leitura quebra quem fazia `CONFIG[k] = v` ou `deepcopy(CONFIG)`; os testes mostram onde.

## Relatório

### O que mudou

- `src/smarty_energy/controladores.py`: contrato `Controlador` e controladores `sem-agente`,
  `regras`, `rl`, `llm` e `plano`, com registro `CONTROLADORES`.
- `evaluation.py`: laço único `simular_dia`/`simular_dias`; os 8 `rodar_*` viraram atalhos de uma
  linha sobre ele, com `cfg` explícito; `avaliar_politica` (MCP) também roda pelo laço único;
  `resumo_mes` recebe `cfg`.
- ADR-0006: `CONFIG` só leitura (`MappingProxyType`). `main.py` passa a config do experimento a
  treino, avaliação e artefatos; o servidor MCP usa sua própria `CFG`; `describe_schema` mostra a
  config do servidor; `runs.resultados_rl` usa a config recebida.
- O SA monta o plano inicial com a mesma config que recebe.
- Contrato de camadas: `controladores` entre `evaluation` e `agents`.
- Testes: `tests/test_controladores.py` (config só leitura, registro, atalho = laço único,
  plano do SA reproduzido pelo laço único). `tests/mcp/test_tools.py` e `test_experiments.py`
  verificam `server.CFG` e que o `CONFIG` não muda.

### Desvios em relação ao plano

Nenhum.

### Resultados

- Testes: 290 passaram, 1 `xfail`, 1 lento fora. Regressão (inclusive Tabela II) e contrato MCP inalterados.
- O plano do SA executado pelo laço único reproduz custo e SOC hora a hora do SA.
- Smoke run igual ao da etapa 5 (mesma seed e config): no teste, sem agente R$ 116,19, regras R$ 103,24, RL R$ 80,51.

### Auditoria

- Algo além do plano? Não.

### Pendências

- Dividir `mcp/server.py` (agora que o estado de config está isolado em `CFG`).
- Servidor MCP com divisões e seleção fora do treino (ADR nova; muda números do MCP).
- `visualization.py` lê os padrões para as linhas de referência (ADR-0006, consequências).
- Controlador "regra da planilha" do FEMS (descarga fixa na ponta), previsto no roadmap: não implementado.
