"""Gera docs/referencia/mapa.md a partir das docstrings do código.

O mapa dá a um agente (ou a uma pessoa) a visão do pacote sem abrir cada arquivo:
para cada módulo, a 1ª linha da docstring e as classes e funções públicas.
Não importa o código (lê com `ast`), então roda sem as dependências.

Uso:  python scripts/gerar_mapa.py           # regrava o mapa
      python scripts/gerar_mapa.py --checar  # falha se o mapa estiver desatualizado
"""

import ast
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PACOTE = RAIZ / "src" / "smarty_energy"
DESTINO = RAIZ / "docs" / "referencia" / "mapa.md"
IGNORAR = ("mcp/dashboard/",)  # cliente Streamlit, será substituído (etapa 10)


def _primeira_linha(no) -> str:
    doc = ast.get_docstring(no) or ""
    linha = doc.strip().split("\n")[0].strip()
    return linha or "(sem docstring)"


def _modulo(caminho: Path) -> list[str]:
    arvore = ast.parse(caminho.read_text(encoding="utf-8"))
    rel = caminho.relative_to(RAIZ).as_posix()
    linhas = [f"### `{rel}`", "", _primeira_linha(arvore), ""]
    for no in arvore.body:
        if isinstance(no, ast.ClassDef | ast.FunctionDef) and not no.name.startswith("_"):
            tipo = "classe" if isinstance(no, ast.ClassDef) else "função"
            linhas.append(f"- `{no.name}` ({tipo}): {_primeira_linha(no)}")
    linhas.append("")
    return linhas


def gerar() -> str:
    linhas = [
        "# Mapa do código",
        "",
        "> Gerado por `scripts/gerar_mapa.py` a partir das docstrings. Não edite à mão:",
        "> mude a docstring e rode o script. O CI falha se este arquivo estiver desatualizado.",
        "",
    ]
    for caminho in sorted(PACOTE.rglob("*.py")):
        rel = caminho.relative_to(PACOTE).as_posix()
        if caminho.name == "__init__.py" or rel.startswith(IGNORAR):
            continue
        linhas += _modulo(caminho)
    return "\n".join(linhas).rstrip() + "\n"


if __name__ == "__main__":
    novo = gerar()
    if "--checar" in sys.argv:
        if not DESTINO.exists() or DESTINO.read_text(encoding="utf-8") != novo:
            sys.exit("docs/referencia/mapa.md desatualizado: rode python scripts/gerar_mapa.py")
        sys.exit(0)
    DESTINO.write_text(novo, encoding="utf-8")
    print(f"Mapa gravado em {DESTINO.relative_to(RAIZ)}")
