# Etapa 1: fundação

> Dono: Pedro. Branch: `claude/project-thread-glcsv6` (feito por um agente; as próximas
> etapas seguem o padrão `etapa-NN/descricao`).

## Plano

### Escopo

| Item | Qual problema resolve? |
|---|---|
| Importar a `main` do mcp-smartenergy com histórico + merge do SA | O repositório novo começa do código usado no artigo, sem perder histórico. |
| Copiar o núcleo do FEMS intacto (`src/fems/`, `tests/fems/`) | Permite gerar dados de qualquer fazenda sem o sistema do André rodando (ADR-0002). |
| ADRs 0001 (regras), 0002 (FEMS), 0003 (teste que falha) | Regras escritas e decisões rastreáveis. |
| `AGENTS.md` e `CLAUDE.md` | Todo agente começa com as regras e o mapa do repositório. |
| Esqueleto de `docs/`, `visao.md`, `roadmap.md`, modelos | Cada documento tem lugar definido. |
| Arquivar documentos obsoletos (`docs/arquivo/`) | Evita que pessoas e agentes leiam a arquitetura de 9 agentes como se fosse a atual. |
| CI (testes obrigatórios, ruff como aviso) | Nenhum PR quebra os testes sem ser visto. |
| Modelo de PR, `CHANGELOG.md`, `.env.example`, `LICENSE` | Processo de PR e uso público do código. |
| Skills `nova-etapa`, `nova-adr`, `fechar-etapa` e hooks | O processo de etapas fica igual para todos os agentes. |

### Fora do escopo

Qualquer mudança de comportamento do código; formatação com ruff; reorganização das
páginas atuais de `docs/`; correção do `pyproject.toml`; issues e GitHub Projects
(criados por uma pessoa).

### Critérios de aceite

- Os testes passam: 191 do SmartEnergy + 68 do FEMS; `test_treino_converge` como `XFAIL`.
- `scripts/protocolo/agregar.py` reproduz a Tabela II (SA = R$ 68,99/dia).
- Nenhum arquivo de `src/smarty_energy/` alterado.

### Riscos

- O merge do SA teve um conflito em `scripts/protocolo/agregar.py`; resolvido mantendo a versão da `main` e aceitando o formato de saída do `braco_sa.py`.
- A licença MIT precisa ser confirmada pela equipe e, se houver exigência da universidade, pelo orientador.

## Relatório

_Preenchido ao fechar a etapa._
