"""Servidor do dashboard: HTTP (FastAPI) + MCP na mesma porta, gerados do registro.

- ``POST /api/op/<operacao>``: cada operação de ``servico/operacoes.py`` (corpo = entrada).
- ``/mcp/``: as mesmas operações como ferramentas MCP (HTTP "streamable").
- ``/docs``: documentação interativa (Swagger); ``/openapi.json`` alimenta o cliente TS.
- ``/``: o front compilado (``web/dist``), se existir.
"""

from __future__ import annotations

import inspect
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from mcp.server.fastmcp import FastMCP

from ..config import _ROOT
from ..servico import exportar, operacoes
from ..servico.erros import ErroDeServico, NaoEncontrado
from ..servico.operacoes import REGISTRO, Operacao

DIR_WEB = _ROOT / "web" / "dist"


def _endpoint_http(op: Operacao):
    if op.entrada is None:

        def endpoint():
            return op.funcao()

        endpoint.__signature__ = inspect.Signature(return_annotation=op.saida)
    else:

        def endpoint(entrada):
            return op.funcao(entrada)

        endpoint.__signature__ = inspect.Signature(
            [
                inspect.Parameter(
                    "entrada", inspect.Parameter.POSITIONAL_OR_KEYWORD, annotation=op.entrada
                )
            ],
            return_annotation=op.saida,
        )
    endpoint.__name__ = op.nome
    return endpoint


def _ferramenta_mcp(op: Operacao):
    """Mesma função, devolvendo dict (o MCP serializa em JSON)."""
    if op.entrada is None:

        def ferramenta() -> dict:
            return op.funcao().model_dump()

        ferramenta.__signature__ = inspect.Signature(return_annotation=dict)
    else:

        def ferramenta(entrada) -> dict:
            return op.funcao(entrada).model_dump()

        ferramenta.__signature__ = inspect.Signature(
            [
                inspect.Parameter(
                    "entrada", inspect.Parameter.POSITIONAL_OR_KEYWORD, annotation=op.entrada
                )
            ],
            return_annotation=dict,
        )
    ferramenta.__name__ = op.nome
    ferramenta.__doc__ = op.descricao
    return ferramenta


def operacoes_mcp() -> list[Operacao]:
    """Operações expostas no MCP: todas menos as de aprovação, que são só pela tela (D7)."""
    return [op for op in REGISTRO.values() if op.efeito != "aprovacao"]


def criar_app(com_fila: bool = True, dir_web: Path | None = None) -> FastAPI:
    """Monta o app. ``com_fila=False`` não liga a thread da fila (testes)."""
    mcp = FastMCP("smartenergy-bancada", streamable_http_path="/")
    for op in operacoes_mcp():
        mcp.add_tool(_ferramenta_mcp(op), name=op.nome, description=f"[{op.efeito}] {op.descricao}")
    app_mcp = mcp.streamable_http_app()

    @asynccontextmanager
    async def ciclo(_app: FastAPI):
        if com_fila:
            operacoes.fila.iniciar()
        async with mcp.session_manager.run():
            yield
        operacoes.fila.parar()

    app = FastAPI(
        title="SmartEnergy: bancada",
        description="Operações da camada de serviço (as mesmas expostas no MCP em /mcp/).",
        version="0.1.0",
        lifespan=ciclo,
    )

    @app.exception_handler(ErroDeServico)
    async def _erro(_req: Request, exc: ErroDeServico):
        return JSONResponse(status_code=exc.status_http, content={"detail": str(exc)})

    for op in REGISTRO.values():
        app.post(
            f"/api/op/{op.nome}",
            response_model=op.saida,
            operation_id=op.nome,
            summary=op.descricao.splitlines()[0] if op.descricao else op.nome,
            description=op.descricao,
            tags=[op.efeito],
        )(_endpoint_http(op))

    @app.get("/api/saude", tags=["leitura"], operation_id="saude")
    def saude() -> dict:
        return {"ok": True, "operacoes": sorted(REGISTRO)}

    @app.get("/api/runs/{run_id}/exportado/{nome}", tags=["leitura"], operation_id="baixar")
    def baixar(run_id: str, nome: str):
        """Baixa um arquivo gerado por `exportar_run`."""
        _, pasta = operacoes.repositorio.pasta(run_id)
        base = (pasta / exportar.PASTA).resolve()
        arquivo = (base / nome).resolve()
        if arquivo.parent != base or not arquivo.is_file():
            raise NaoEncontrado(f"Arquivo '{nome}' não encontrado; exporte o run antes.")
        return FileResponse(arquivo, filename=f"{run_id}_{nome}")

    app.mount("/mcp", app_mcp)

    dist = dir_web or DIR_WEB
    if (dist / "index.html").exists():

        @app.get("/{caminho:path}", include_in_schema=False)
        def front(caminho: str):
            if caminho.startswith(("api/", "mcp")):
                raise NaoEncontrado(f"Rota inexistente: /{caminho}")
            arquivo = (dist / caminho).resolve()
            if caminho and arquivo.is_file() and dist.resolve() in arquivo.parents:
                return FileResponse(arquivo)
            return FileResponse(dist / "index.html")

    return app
