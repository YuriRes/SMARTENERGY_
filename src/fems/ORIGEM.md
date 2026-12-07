# Origem desta pasta

Este é o **núcleo do FEMS** (Farm Energy Management System), copiado **intacto**
do repositório do André Ribeiro. Ver [ADR-0002](../../docs/decisoes/0002-fems-copiado-intacto.md).

| Campo | Valor |
|---|---|
| Repositório | https://github.com/iamandreribeiro/fems |
| Commit | `e54a3a29c306bdc7eed51dfc94aecb2752a4adc1` (2026-08-24) |
| Copiado em | 2026-12-07 |
| Autor do código | André Ribeiro |
| Autorização | André autorizou a cópia e a publicação neste repositório público (registrado por Pedro em 07/12/2026). |

## O que foi copiado

- `src/fems/__init__.py`, `src/fems/py.typed`
- `src/fems/domain/` (configuração, instanciação e motor de simulação)
- `src/fems/data/` (catálogo, fazendas de referência, clima de 2025)
- Testes: `tests/unit/` → `tests/fems/`, e `tests/test_baseline.py` → `tests/fems/test_baseline.py`

## O que ficou de fora

API (FastAPI), banco (Postgres, Alembic, repositórios), serviços, scripts
(`gerar_dataset.py` etc.) e o front (`fems-ui`). Continuam no repositório do André.

## Regras

- **Não editar os arquivos desta pasta.** Adaptações ficam fora dela (adaptador
  `FonteDeDados` do SmartEnergy, etapa 3 do roadmap).
- Esta pasta está isenta das regras de estilo do projeto (ruff, docstrings, tamanho).
- Para trazer uma versão nova do FEMS: copiar de novo a partir de um commit do
  repositório de origem e atualizar a tabela acima.
- Se for inevitável alterar algo aqui, registrar a alteração abaixo, com o motivo.

## Alterações locais

Nenhuma.
