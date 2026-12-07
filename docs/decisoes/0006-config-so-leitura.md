---
status: proposta
data: 2026-12-07
decisores: [Pedro, Yuri]
---

# ADR-0006: `CONFIG` só leitura e config explícita

## Contexto

O `CONFIG` do pacote era um dicionário global mutável. O servidor MCP o alterava em
tempo de execução (`configure_reward_weights` e `load_experiment`, `mcp/server.py`) e o
`main.py --config` fazia `CONFIG.update(...)` (etapa 4). Como a avaliação lia o `CONFIG`
direto (`evaluation.py`), uma mudança de peso no servidor mudava, sem aviso, qualquer
outro código que rodasse no mesmo processo, e os testes precisavam restaurar o global à mão.

## Fatores da decisão

- Reprodutibilidade: a config de um run deve ser a que foi passada a ele, e só ela.
- Comparação justa: todos os controladores avaliados com a mesma config, explícita.
- Não mudar números nem o contrato MCP.

## Opções consideradas

1. Manter o global mutável e documentar.
2. **`CONFIG` só leitura (padrões) e config passada adiante por quem a cria.**
3. Remover o `CONFIG` e exigir config em toda chamada (muitas assinaturas mudam de uma vez).

## Decisão

Opção 2. `CONFIG` vira um `MappingProxyType` com os padrões de `Config`; alterar gera
`TypeError`. Quem precisa de outra config faz uma cópia (`dict(CONFIG)`, `ajustar_decay`,
`carregar_config`) e a passa a treino, avaliação e ambiente. O servidor MCP mantém sua
config em `server.CFG`; as tools leem e alteram só ela.

## Consequências

- Os pesos alterados pelo MCP não vazam para o resto do processo. Dois testes do MCP
  passaram a verificar `server.CFG` (e que o `CONFIG` continua no padrão) em vez do global.
- O contrato MCP e os números de regressão não mudam.
- Figuras de `visualization.py` ainda leem `soc_min_pct` e `secador_meta_kwh` dos padrões;
  com config diferente, as linhas de referência dos gráficos mostram o padrão.
