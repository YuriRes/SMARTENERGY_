"""Contrato do servidor MCP: nomes, descrições e esquemas de entrada das tools.

Mudar o contrato MCP exige ADR (ADR-0001). Este teste acusa qualquer mudança,
inclusive as acidentais de uma refatoração. Se a mudança for intencional:
``SMARTENERGY_ATUALIZAR_CONTRATO=1 python -m pytest tests/mcp/test_contrato_mcp.py``
no mesmo PR da ADR.
"""

import asyncio
import importlib
import json
import os
import sys
from pathlib import Path

REFERENCIA = Path(__file__).resolve().parents[1] / "referencias" / "contrato_mcp.json"
_SERVER_MOD = "smarty_energy.mcp.server"


def contrato(server) -> dict:
    tools = asyncio.run(server.mcp.list_tools())
    return {
        t.name: {"descricao": t.description, "entrada": t.inputSchema}
        for t in sorted(tools, key=lambda t: t.name)
    }


def test_contrato_mcp_inalterado(monkeypatch, dia_fake, tarifa_fake):
    from smarty_energy import data_loader

    monkeypatch.setattr(
        data_loader,
        "carregar_dados",
        lambda *_a, **_k: ([dia_fake.copy() for _ in range(7)], tarifa_fake.copy()),
    )
    sys.modules.pop(_SERVER_MOD, None)
    atual = contrato(importlib.import_module(_SERVER_MOD))
    if os.getenv("SMARTENERGY_ATUALIZAR_CONTRATO") == "1":
        REFERENCIA.write_text(json.dumps(atual, indent=1, ensure_ascii=False) + "\n")
    esperado = json.loads(REFERENCIA.read_text())
    assert sorted(atual) == sorted(esperado), "tools adicionadas ou removidas"
    for nome in esperado:
        assert atual[nome] == esperado[nome], f"contrato da tool {nome} mudou"
