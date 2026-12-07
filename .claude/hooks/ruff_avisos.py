"""Hook PostToolUse: mostra avisos do ruff no arquivo .py editado.

Só aponta problemas; não reformata (o código importado ainda não está formatado,
ver etapa 2). Arquivos de src/fems são ignorados (ADR-0002).
"""

import json
import shutil
import subprocess
import sys

entrada = json.load(sys.stdin)
caminho = entrada.get("tool_input", {}).get("file_path", "")

if not caminho.endswith(".py") or "/src/fems/" in caminho or "/tests/fems/" in caminho:
    sys.exit(0)
if shutil.which("ruff") is None:
    sys.exit(0)

r = subprocess.run(
    ["ruff", "check", "--quiet", caminho], capture_output=True, text=True, check=False
)
if r.stdout.strip():
    print(f"Avisos do ruff em {caminho}:\n{r.stdout.strip()}", file=sys.stderr)
    sys.exit(2)  # devolve os avisos ao Claude, sem desfazer a edição
sys.exit(0)
