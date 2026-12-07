# Servidor MCP: regras locais

- **stdout é o canal do protocolo** no transporte stdio: nada de `print`; use `logging`
  (configurado para stderr em `server.py`).
- O contrato das tools (nome, descrição, parâmetros) está travado em
  `tests/mcp/test_contrato_mcp.py`. Mudar contrato exige ADR (skill `mudar-comportamento`).
- A config do servidor é `CFG` (cópia dos padrões); o `CONFIG` do pacote é só leitura (ADR-0006).
- O servidor guarda estado em variáveis globais do módulo (`iql`, `env`, `DIAS`, `CFG`, ...);
  os testes recarregam o módulo para isolar esse estado. Não crie estado em outro módulo
  sem ajustar os testes.
- Física e avaliação vêm do pacote (`environment`, `evaluation.avaliar_politica`):
  o MCP não reimplementa física (`tests/mcp/test_fisica_unificada.py`).
- Para usar o servidor numa sessão do Claude Code: `.mcp.json` na raiz (stdio).
