@AGENTS.md

# Específico do Claude Code

- Skills do projeto em `.claude/skills/`: use `nova-etapa` para planejar uma etapa,
  `nova-adr` para registrar uma decisão e `fechar-etapa` para o relatório e a auditoria.
- Antes de abrir um PR: `/simplify` e `/code-review`; se mexer no MCP ou na rede, `/security-review`.
- Os hooks de `.claude/settings.json` apontam avisos do ruff após cada edição em `.py`
  e bloqueiam push na `main`. Não contorne os hooks.
- Commits sem a linha `Co-Authored-By` do Claude (regra 9 da ADR-0001).
