# Roadmap

> Proposta — 07/12/2026. Cada etapa tem um arquivo `etapa-NN-nome.md` (plano antes do
> código, relatório ao fechar), um dono, uma issue, um branch e um PR.

Princípio: primeiro uma rede de segurança, depois a refatoração. Nenhuma etapa de
refatoração pode mudar resultados sem que um teste acuse.

| Etapa | Objetivo | Saída principal | Status |
|---|---|---|---|
| 0 | Diagnóstico | Relatório só de leitura do código importado ([etapa-00](etapa-00-diagnostico.md)). | feito (aguarda revisão) |
| 1 | Fundação | Código importado (main do mcp-smartenergy + SA), FEMS intacto, ADRs 0001–0003, `AGENTS.md`/`CLAUDE.md`, esqueleto de `docs/`, CI, skills e hooks mínimos. Sem mudança de comportamento ([etapa-01](etapa-01-fundacao.md)). | PR aberto |
| 2 | Rede de segurança | Testes de regressão com números de referência; investigação do `test_treino_converge`; ADR da divisão treino/validação/teste; formatação com ruff e ruff obrigatório no CI; correção do `pyproject.toml` ([etapa-02](etapa-02-rede-de-seguranca.md)). | feito (aguarda revisão) |
| 3 | Rastreabilidade de runs | Run com ID, config, seed, hash dos dados, commit, versões, logs estruturados, métricas tabulares e marca de "sujo" ([etapa-03](etapa-03-rastreabilidade.md)). | feito (aguarda revisão) |
| 4 | Config tipada | `Config` tipada com validação; experimento = arquivo TOML (`--config`). O global continua até a etapa 6 ([etapa-04](etapa-04-config-tipada.md)). | feito (aguarda revisão) |
| 5 | Dados | Contrato `FonteDeDados`; fonte FEMS gerada na hora; planilha local por caminho; divisões nomeadas; `main.py` com treino/seleção/teste separados ([etapa-05](etapa-05-dados.md)). | feito (aguarda revisão) |
| 6 | Controladores | Contrato `Controlador` (sem agente, regras, RL, LLM, plano do SA); laço de avaliação único; `CONFIG` só leitura (ADR-0006) ([etapa-06](etapa-06-controladores.md)). | feito (aguarda revisão) |
| 7 | Camadas e módulos | `environment` não depende mais de `agents`; contrato de camadas (`import-linter`) no CI; teste do contrato MCP; esquema do MCP em módulo próprio. Divisão do `mcp/server` adiada para depois da etapa 6 ([etapa-07](etapa-07-camadas.md)). | parcial (aguarda revisão) |
| 8 | Documentação | Migrar páginas atuais para o Diátaxis; MkDocs + mkdocstrings; README e glossário. | a fazer |
| 9 | Ferramentas para agentes | Mapa do código gerado das docstrings, `.mcp.json`, `pyright-lsp`, hook de início de sessão, 3 skills e 2 subagentes ([etapa-09](etapa-09-ferramentas-agentes.md)). | feito (aguarda revisão) |
| 10 | Dashboard | Plano aprovado: um dashboard só, React+TS sobre uma API e o MCP (mesma camada de serviço), jobs em fila, config versionada, FEMS sem Postgres, 9 telas ([etapa-10](etapa-10-dashboard.md)). Implementação a fazer. | planejado (aguarda revisão) |
| 11+ | Frentes de pesquisa | LLM revisora, generalização, tarifa dinâmica, multi-dia. | a fazer |

## Decisões já tomadas

- Documentação em `docs/` (não Wiki), Diátaxis, ADRs em MADR.
- Regras do projeto: [ADR-0001](../decisoes/0001-regras-do-projeto.md).
- FEMS copiado intacto: [ADR-0002](../decisoes/0002-fems-copiado-intacto.md).
- Idioma: português.
