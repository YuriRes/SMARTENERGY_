"""Executor de um job: roda o comando, grava a saída e o código de saída.

Uso (chamado pela fila, não por pessoas):
    python -m smarty_energy.servico.executor <pasta_do_job> -- <comando...>
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[1] != "--":
        print(__doc__, file=sys.stderr)
        return 2
    pasta = Path(argv[0])
    comando = argv[2:]
    with open(pasta / "saida.log", "ab") as log:
        log.write(f"$ {' '.join(comando)}\n".encode())
        log.flush()
        try:
            codigo = subprocess.call(comando, stdout=log, stderr=subprocess.STDOUT)
        except OSError as e:
            log.write(f"[executor] falha ao iniciar: {e}\n".encode())
            codigo = 127
        log.write(f"\n[executor] fim, código de saída {codigo}\n".encode())
    (pasta / "codigo_saida.txt").write_text(str(codigo), encoding="utf-8")
    return codigo


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
