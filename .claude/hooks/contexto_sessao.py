"""Hook SessionStart: diz ao agente em que branch e etapa ele está.

O texto impresso entra no contexto da sessão. Curto de propósito: aponta os
arquivos a ler, não repete o conteúdo deles.
"""

import re
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def git(*args: str) -> str:
    r = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=False)
    return r.stdout.strip()


branch = git("branch", "--show-current") or "(HEAD destacado)"
linhas = [f"Branch atual: {branch}."]

m = re.match(r"etapa-(\d+)/", branch)
if m:
    planos = sorted((RAIZ / "docs" / "plano").glob(f"etapa-{int(m.group(1)):02d}-*.md"))
    if planos:
        linhas.append(
            f"Etapa em andamento: leia {planos[0].relative_to(RAIZ).as_posix()} antes de mexer."
        )
    else:
        linhas.append(
            "Não há plano para esta etapa: use a skill nova-etapa antes de escrever código."
        )
elif branch == "main":
    linhas.append(
        "Você está na main: crie um branch (etapa-NN/, fix/, docs/, exp/) antes de mudar algo."
    )

alterados = git("status", "--porcelain")
if alterados:
    linhas.append(f"Há {len(alterados.splitlines())} arquivo(s) com alterações não commitadas.")

linhas.append(
    "Regras: AGENTS.md e docs/decisoes/0001-regras-do-projeto.md. Mapa: docs/referencia/mapa.md."
)
print("\n".join(linhas))
