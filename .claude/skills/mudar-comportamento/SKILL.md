---
name: mudar-comportamento
description: Conduz uma mudança intencional na física, recompensa, estados, ações, divisão de dados ou contrato MCP do SmartEnergy - ADR antes, código, referências de regressão e docs no mesmo PR. Use sempre que um teste de regressão ou de contrato falhar de propósito.
---

# Mudar o comportamento do simulador ou do MCP

1. **ADR antes do código** (skill `nova-adr`): por que mudar, opções, efeito esperado
   nos números. Status `proposta` até uma pessoa aceitar.
2. Escreva primeiro o teste que mostra o comportamento novo (ele deve falhar antes da mudança).
3. Implemente a mudança mínima. Física controlável só em `src/smarty_energy/`;
   `src/fems/` não se edita (ADR-0002).
4. Rode `python -m pytest tests -m "not slow"`. As falhas esperadas são só as de
   regressão (`tests/test_regressao.py`) e, se mexeu no MCP, a de contrato
   (`tests/mcp/test_contrato_mcp.py`). Qualquer outra falha é efeito colateral: investigue.
5. Atualize as referências no mesmo PR:
   - regressão: `PYTHONPATH=src python scripts/atualizar_referencias.py`
   - contrato MCP: `SMARTENERGY_ATUALIZAR_CONTRATO=1 python -m pytest tests/mcp/test_contrato_mcp.py`
   - números da Tabela II fixos em `test_regressao.py`: altere à mão, citando a ADR.
6. Registre no PR a diferença dos números (antes e depois) e o motivo.
7. Atualize a documentação afetada e `docs/referencia/mapa.md` (`python scripts/gerar_mapa.py`).
