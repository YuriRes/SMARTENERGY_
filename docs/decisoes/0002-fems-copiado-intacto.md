---
status: proposta
data: 2026-12-07
decisores: [Pedro, André]
---

# ADR-0002: Copiar o núcleo do FEMS intacto

## Contexto

O SmartEnergy lê .parquet gerados pelo FEMS (André Ribeiro), um sistema à parte com
API FastAPI, Postgres e front React. O motor de simulação do FEMS
(`fems.domain.simulation.engine.simular_fazenda`) é puro: gera as 8.760 horas de uma
fazenda paramétrica a partir de uma config e de uma seed, sem banco. Gerar dados
direto dele é necessário para a frente de generalização (outras fazendas e cenários)
e para a reprodutibilidade.

O André autorizou copiar o código para este repositório público.

A "bateria" do FEMS (`domain/simulation/bateria.py`) é uma regra de planilha:
descarrega uma potência fixa em toda hora de ponta, sem SoC. Não é uma física de
bateria.

## Opções consideradas

1. Continuar lendo .parquet gerados à mão.
2. Depender do repositório do FEMS como biblioteca (traz FastAPI, asyncpg e Alembic).
3. Usar a API HTTP do FEMS (exige Postgres e servidor só para treinar).
4. **Copiar o núcleo intacto**, numa pasta própria, com registro de origem.
5. Copiar e refatorar livremente.

## Decisão

Opção 4. `src/fems/` recebe `domain/` e `data/` sem alterações, com os testes em
`tests/fems/`. A origem (repositório, commit, autorização) fica em
`src/fems/ORIGEM.md`. A conexão com o SmartEnergy é feita fora dessa pasta, num
adaptador `FonteDeDados` (etapa 3).

Divisão de responsabilidades:
- **FEMS:** cenário e dados exógenos (fazenda, cargas nominais, geração, clima, tarifa).
- **SmartEnergy:** toda a física controlável (bateria com SoC, cortes, limite de conexão, custo).
- A regra de bateria do FEMS vira um controlador de referência ("regra da planilha") no SmartEnergy.

## Consequências

- Dependência nova: `pydantic>=2`.
- `src/fems/` fica isento das regras de estilo; alterações nela precisam ser registradas no `ORIGEM.md`.
- Melhorias futuras do André entram copiando de novo a partir de um commit novo.
- A opção 5 pode substituir esta ADR se as versões divergirem demais.
- Pendente: o repositório do FEMS não tem licença; o ideal é o André adicionar uma.
