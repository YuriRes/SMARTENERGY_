# Etapa 4: config tipada

> Dono: Pedro. Branch: `etapa-04/config-tipada` (empilhado sobre a etapa 3).
> Executada por um agente, sem acompanhamento, na noite de 06–07/12/2026.

## Plano

### Escopo

| Item | Qual problema resolve? |
|---|---|
| `Config` (dataclass) com tipos e padrões, em `config.py` | O dicionário `CONFIG` aceitava qualquer chave e qualquer tipo; erro de digitação passava em silêncio. |
| `carregar_config(arquivo.toml)` com validação | Experimento = arquivo versionável, não edição de código. |
| `main.py --config ARQUIVO.toml`, caminho gravado no rastro | Rodar uma variação sem mexer no código e saber depois qual arquivo foi usado. |
| `configs/exemplo.toml` | Modelo comentado para novos experimentos. |

### Fora do escopo

Remover o `CONFIG` global: o servidor MCP o altera em tempo de execução
(`configure_reward_weights` e afins) e `evaluation`/`environment` o leem direto. Passar a
config explícita por essas camadas é parte do contrato `Controlador` e do laço único (etapa 6).

### Critérios de aceite

- `CONFIG` idêntico ao anterior (mesmas chaves, ordem, tipos e valores); regressão inalterada.
- Chave desconhecida, tipo errado ou float em campo inteiro geram `ValueError` com a chave no texto.
- Um TOML sobrescreve só o que declara.

### Riscos

- `tomllib` exige Python 3.11: `requires-python` sobe de 3.10 para 3.11 (o CI já usa 3.12).

## Relatório

### O que mudou

- `config.py`: `Config` (dataclass) com `como_dict()` e `de_dict()`; `CONFIG = Config().como_dict()`;
  `carregar_config(caminho)`.
- `main.py --config`; `rastro["arquivo_config"]`.
- `configs/exemplo.toml`; `tests/test_config.py` (7 testes).
- `pyproject.toml`: `requires-python >= 3.11`.

### Desvios em relação ao plano

O roadmap previa "fim do `CONFIG` global" nesta etapa. Ficou parcial: o global continua,
agora gerado pela dataclass. Tentei passar a config explícita por `evaluation.py`, mas isso
mexe nas 8 funções `rodar_*` que a etapa 6 vai substituir; desfiz para não fazer o trabalho
duas vezes. O roadmap foi ajustado.

### Resultados

- Testes: 273 passaram, 1 `xfail`, 1 lento fora. Regressão idêntica.

### Auditoria

- `ruff`: limpo. Algo além do plano? Não.

### Pendências

- Fim do `CONFIG` global e da mutação pelo servidor MCP (etapa 6).
- Os scripts do protocolo ainda ajustam `CONFIG` em código; migrar para TOML na etapa 5 ou 6.
