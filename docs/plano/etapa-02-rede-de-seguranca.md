# Etapa 2: rede de segurança

> Dono: Pedro. Branch: `etapa-02/rede-de-seguranca` (empilhado sobre a fundação).
> Executada por um agente, sem acompanhamento, na noite de 06–07/12/2026. As decisões
> tomadas sem o Pedro estão em `/mnt/project-files/smartenergy/entrega/pendencias.md`.

## Plano

### Escopo

| Item | Qual problema resolve? |
|---|---|
| Testes de regressão com os números atuais | Nenhuma refatoração das etapas seguintes pode mudar resultados sem que um teste acuse. |
| Investigar `test_treino_converge` | O CI tem uma falha esperada sem causa conhecida (ADR-0003). |
| ADR da divisão treino/validação/teste | O checkpoint é escolhido nos dias de treino (diagnóstico, seção 6). |
| Formatar com ruff e tornar o ruff obrigatório | Regra 11 da ADR-0001; a exceção da fundação termina aqui. |
| Corrigir o `pyproject.toml` | `pip install -e .` falhava (build-backend inválido). |

### Fora do escopo

Implementar a divisão de dados (etapa 5); mudar o critério de convergência sem
aprovação; docstrings (regra "D" do ruff, etapa 8); mypy (etapa 4, junto da config tipada).

### Critérios de aceite

- Testes de regressão cobrindo ambiente, controladores de referência, treino curto e a Tabela II.
- Uma mudança mínima na física derruba pelo menos um teste de regressão.
- `ruff check .` e `ruff format --check .` limpos e obrigatórios no CI.
- Os testes de regressão passam **antes e depois** da formatação.
- `pip install -e .` funciona.

### Riscos

- A formatação em massa mexe em ~70 arquivos: mitigado pelos testes de regressão e pelo `.git-blame-ignore-revs`.
- Remover variáveis sem uso pode mudar comportamento se a expressão tiver efeito colateral: só foram removidas chamadas puras de cálculo.

## Relatório

### O que mudou

- `tests/test_regressao.py` + `tests/referencias/regressao_fems_jan.json`: soma de cada
  campo do histórico horário para sem agente e heurístico (31 dias de jan/FEMS), treino
  curto (300 episódios, 7 dias, seed 42) e custo médio do caso base (R$ 116,186155) e
  das regras (R$ 103,235553) nos 92 dias de teste da Tabela II.
- `scripts/atualizar_referencias.py` para regenerar as referências quando uma mudança for intencional.
- ADR-0004 (divisão 243/30/92 por meses) e ADR-0005 (critério de convergência), ambas **propostas**.
- `ruff format` em 71 arquivos (commit isolado, em `.git-blame-ignore-revs`); correções seguras e
  manuais dos avisos restantes; CI com ruff obrigatório.
- `pyproject.toml`: `build-backend = "setuptools.build_meta"`.

### Desvios em relação ao plano

- O critério de convergência **não foi alterado**: mudar um teste exige aprovação (ADR-0005).
- `tests/test_stress_restricoes.py:257` tem uma variável calculada e nunca verificada
  (`eps_series_2a_leva`); ficou com `noqa` e foi para as pendências, porque o assert
  que falta precisa de quem escreveu o teste.

### Resultados

- Testes: 263 passaram, 1 `xfail` (`test_treino_converge`), 1 lento fora.
- Sensibilidade: mudar `eficiencia_descarga` de 0,95 para 0,9501 derruba 2 testes de regressão.
- Tabela II (`agregar.py`): idêntica antes e depois.
- Convergência: seeds 0–4 a 3.000 episódios ficam entre 0,49% e 4,84%; a seed 42 dá 5,14% (detalhes na ADR-0005).

### Auditoria

- `vulture src --min-confidence 80`: nada.
- `deptry .`: `openai` e `httpx` usados sem estarem declarados (vêm como dependências
  transitivas); `pytest` nas dependências de produção; `click` está fixado de propósito (Streamlit).
  Registrado nas pendências.
- Algo além do plano? Não.

### Pendências

- Aprovar ADR-0004 e ADR-0005.
- Assert faltando em `tests/test_stress_restricoes.py:257`.
- Declarar `openai` e `httpx` como dependências opcionais (etapa 4 ou 8).
