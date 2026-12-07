"""Hook PreToolUse: bloqueia push direto na main (regra 8 da ADR-0001)."""

import json
import re
import sys

entrada = json.load(sys.stdin)
comando = entrada.get("tool_input", {}).get("command", "")

if re.search(r"\bgit\s+push\b", comando) and re.search(r"(\bmain\b|:main\b|HEAD:main)", comando):
    print(
        "Push direto na main é proibido (ADR-0001, regra 8). "
        "Envie seu branch e abra um PR.",
        file=sys.stderr,
    )
    sys.exit(2)
sys.exit(0)
