"""Sobe o servidor do dashboard.

python -m smarty_energy.api                 # http://127.0.0.1:8020
python -m smarty_energy.api --porta 9000
python -m smarty_energy.api --openapi web/openapi.json   # só grava o esquema e sai
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Servidor do dashboard da bancada.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--porta", type=int, default=8020)
    parser.add_argument("--openapi", metavar="ARQUIVO", help="Grava o OpenAPI e sai.")
    args = parser.parse_args()

    from .app import criar_app

    if args.openapi:
        app = criar_app(com_fila=False)
        Path(args.openapi).write_text(
            json.dumps(app.openapi(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"OpenAPI gravado em {args.openapi}")
        return

    import uvicorn

    print(f"Dashboard: http://{args.host}:{args.porta}   (API em /docs, MCP em /mcp/)")
    uvicorn.run(criar_app(), host=args.host, port=args.porta)


if __name__ == "__main__":
    main()
