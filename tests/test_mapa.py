"""O mapa do código (docs/referencia/mapa.md) acompanha as docstrings."""

import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def test_mapa_do_codigo_atualizado():
    r = subprocess.run(
        [sys.executable, str(RAIZ / "scripts" / "gerar_mapa.py"), "--checar"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0, r.stderr
