@AGENTS.md

# Específico do Claude Code

- Skills do projeto em `.claude/skills/`: `nova-etapa` (planejar), `nova-adr` (decisão),
  `fechar-etapa` (relatório e auditoria), `rodar-experimento`, `mudar-comportamento`
  (física, recompensa, dados ou contrato MCP) e `corrigir-bug`.
- Subagentes em `.claude/agents/`: `revisor-de-etapa` (antes do PR) e
  `auditor-de-avaliacao` (antes de citar um número).
- `.mcp.json` registra o servidor MCP do projeto (stdio); `pyright-lsp` fica habilitado em
  `.claude/settings.json` (instale uma vez: `claude plugin install pyright-lsp@claude-plugins-official --scope project`
  e `pip install pyright`).
- Antes de abrir um PR: `/simplify` e `/code-review`; se mexer no MCP ou na rede, `/security-review`.
- Os hooks de `.claude/settings.json` dizem o branch e a etapa ao abrir a sessão, apontam
  avisos do ruff após cada edição em `.py` e bloqueiam push na `main`. Não contorne os hooks.
- Commits sem a linha `Co-Authored-By` do Claude (regra 9 da ADR-0001).
