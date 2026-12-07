---
status: proposta
data: 2026-12-07
decisores: [Pedro, Yuri]
---

# ADR-0001: Regras do projeto

## Contexto

O SMARTENERGY_ junta o histórico do Smart_Energy (Yuri) e do mcp-smartenergy
(Luccas), e passa a receber o núcleo do FEMS (André). Várias pessoas e vários
agentes de IA trabalham nele ao mesmo tempo, e o repositório é público. Sem regras
escritas, a documentação envelhece, resultados ficam sem rastro e a avaliação pode
favorecer um método sem ninguém perceber (ver `docs/plano/etapa-00-diagnostico.md`).

O texto-base destas regras foi proposto pelo Yuri e completado com as decisões
tomadas pelo Pedro em 06–07/12/2026.

## Decisão

Adotar as regras abaixo. Elas só mudam por PR que altera este documento e registra a
mudança numa nova ADR.

### 1. Objetivo

O SmartEnergy é uma **bancada de pesquisa** para gestão de energia em fazendas
irrigadas: simula a fazenda e compara, sob a mesma física e os mesmos dados,
controladores de RL, regras, otimização e LLM (ver `docs/visao.md`).

O repositório existe para:
1. **Ser bem documentado:** qualquer pessoa entende o código sem perguntar a quem escreveu.
2. **Facilitar a escrita de artigos:** todo número, tabela e figura pode ser citado e reproduzido.
3. **Tornar o treino rastreável, observável e entendível:** cada execução sabe de onde veio, o que fez e o que produziu.
4. **Ser extensível:** novos controladores, fazendas e fontes de dados entram sem reescrever o que existe.
5. **Ser operável por agentes de IA:** navegável, documentado e com ferramentas para agentes.

Toda regra abaixo serve a pelo menos um desses objetivos. Regra que não serve, sai.

### 2. Princípios

- **Reprodutível antes de rápido.** Um resultado sem config, dados, seed e commit não existe.
- **Avaliação honesta.** O conjunto de teste só é usado na avaliação final.
- **Código mínimo.** Só entra o que resolve um problema da etapa. Na dúvida, apagar em vez de comentar.
- **Documentação junto com o código.** Mudou o comportamento, muda a doc no mesmo PR.
- **Repositório público e seguro.** Sem dados reais, segredos ou caminhos pessoais. Variáveis de ambiente documentadas em `.env.example`.
- **Tudo em português:** código, documentação, commits, PRs e issues. Nomes de arquivo de documentação em kebab-case, sem acento.

### 3. Rastreabilidade e observabilidade do treino

- Toda execução gera um diretório de run com ID único contendo: config completa, seed, hash da base de dados, commit do Git, versões das dependências, logs e métricas.
- Logs estruturados com níveis (início, progresso por episódio, avaliação, fim). Nada de `print` solto no núcleo.
- Métricas por episódio salvas em formato tabular (CSV ou Parquet).
- Divisão treino/validação/teste fixa e registrada em ADR. O checkpoint é escolhido na validação.
- Execução com código não commitado fica marcada como "suja" e não pode ir para artigo.

### 4. Apoio a artigos

- Cada resultado citado em artigo tem uma página em `docs/experimentos/` com: pergunta, config, dados, seed, commit, comando para reproduzir e resultado.
- Tabelas e figuras são geradas por script a partir dos runs, nunca editadas à mão.
- Um glossário em `docs/referencia/` padroniza termos e símbolos.
- Decisões de método (recompensa, hiperparâmetros, baselines) ficam em ADRs.

### 5. Arquitetura

- **Camadas com dependência num só sentido:** domínio (física, bateria, cargas, tarifa) → controladores → treino e avaliação → interfaces (CLI, MCP, dashboard). Interfaces não têm lógica. Verificado com `import-linter` no CI.
- **Contratos explícitos** (`typing.Protocol`) nos pontos que já variam: `Controlador`, `FonteDeDados`, `Tarifa`. Implementações registradas por nome e escolhidas pela config.
- **Config tipada** (dataclasses), um arquivo por experimento, passada como argumento; sem estado global.
- **Núcleo sem I/O:** física e agentes não leem arquivo nem chamam rede; dependências entram pelo construtor.
- **Testes de contrato:** toda implementação de um contrato passa a mesma bateria de testes.
- Módulos com até ~400 linhas; acima disso, dividir.
- Abstração nova só com 2 ou mais implementações reais, ou uma já aprovada no plano de uma etapa. Ponto de extensão novo exige ADR.
- A física controlável (bateria, cortes, limite de conexão) existe **só** no simulador. O FEMS fornece apenas dados exógenos (ADR-0002).

### 6. Dados

- A base é escolhida pela config: FEMS (gerada na hora) ou base local por caminho configurado, nunca versionada.
- A divisão treino/validação/teste também é escolhida pela config, a partir de divisões nomeadas e registradas em ADR.
- O contrato de dados (colunas, unidades, papel de cada carga) é documentado e testado.

### 7. Documentação

- Estrutura de `docs/` pelo Diátaxis: `tutoriais/`, `guias/`, `referencia/`, `explicacao/`, mais `decisoes/` (ADRs em MADR), `plano/`, `experimentos/` e `arquivo/`. Modelos em `docs/_modelos/`.
- Nenhum `.md` fora de `docs/`, exceto `README.md`, `AGENTS.md`, `CLAUDE.md`, `CHANGELOG.md` e arquivos de origem (ex.: `src/fems/ORIGEM.md`).
- Funções públicas têm tipos e docstring em português, no padrão NumPy.
- A referência da API é gerada a partir do código (MkDocs + mkdocstrings).
- Material obsoleto vai para `docs/arquivo/` com aviso no topo, em vez de ser apagado.
- Documentação no repositório, não na Wiki do GitHub.

### 8. Branches

- `main` protegida: só recebe PR com CI verde e **1 aprovação humana** de outra pessoa. Nada de push direto.
- Branches curtos, criados a partir da `main`: `etapa-NN/descricao`, `fix/descricao`, `docs/descricao`, `exp/descricao`.
- Merge por squash. O branch é apagado depois do merge.
- Cada pessoa ou agente trabalha só no próprio branch e não edita o plano de etapa de outra pessoa.

### 9. Commits

- Conventional Commits em português: `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `exp:`, `chore:`.
- Assunto no imperativo, até 72 caracteres. Ex.: `fix: corrige estado inicial da bateria`.
- Um assunto por commit. O corpo explica o porquê quando não é óbvio.
- Sem coautoria do Claude.

### 10. Pull requests

Modelo de PR (`.github/pull_request_template.md`) com checklist: o que mudou e por
quê; como foi testado, com o resultado do smoke run (treino curto + avaliação);
documentação atualizada; precisa de ADR.

Antes de abrir: `/simplify` e `/code-review`. Se mexer no MCP ou na rede, também `/security-review`.

### 11. Testes

- Bug corrigido começa com um teste que reproduz o erro.
- Proibido pular, apagar ou relaxar teste para o CI passar sem ADR.
- Física testada com dados pequenos e reais, sem mocks.
- Testes de regressão com números de referência e tolerância.
- ruff obrigatório no CI; mypy estrito começando pelo núcleo.
- Teste de mutação (`mutmut`) no núcleo uma vez por etapa, sem travar o PR.

### 12. Etapas

- Cada etapa tem `docs/plano/etapa-NN.md`, escrito antes do código: escopo, fora de escopo, critérios de aceite e riscos. Cada item responde "qual problema resolve?".
- Cada etapa tem um dono, uma issue e um card no GitHub Projects.
- No fechamento, o mesmo arquivo ganha o relatório: o que mudou, desvios, resultados e pendências.
- Auditoria com `vulture` e `deptry` no fechamento, como aviso no CI, e a pergunta "algo foi feito além do plano?".
- `CHANGELOG.md` curto, atualizado a cada etapa.

### 13. Contexto para agentes de IA

- `AGENTS.md` é a fonte das instruções para qualquer agente; `CLAUDE.md` importa o `AGENTS.md` e acrescenta só o que é do Claude.
- `CLAUDE.md` curtos por subsistema, quando houver regra local.
- Skills versionadas em `.claude/skills/` e hooks em `.claude/settings.json`.
- O que importa para outras pessoas ou sessões vai para o repositório (plano, ADR, relatório), não para a memória local do agente.

## Consequências

- O código atual não cumpre várias destas regras (ver diagnóstico). As regras valem
  para código novo desde já; o código existente é adequado pelas etapas do roadmap.
- Exceções temporárias registradas: o ruff roda como aviso até a etapa de formatação
  (etapa 1); `test_treino_converge` é falha esperada até a investigação (ADR-0003).
- A pasta `src/fems/` está isenta das regras de estilo (ADR-0002).
