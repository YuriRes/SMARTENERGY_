# Visão do SmartEnergy

> Proposta — 07/12/2026. Decisões tomadas por Pedro (com Yuri e André).

## O que é

Uma **bancada de pesquisa** para gestão de energia em fazendas de grãos irrigadas.
Ela simula a fazenda (geração solar e eólica, bateria, cargas, tarifa e limite de
conexão) e permite comparar, sob a mesma física e os mesmos dados, diferentes
formas de controle: agentes de aprendizado por reforço, regras, otimização (SA) e
modelos de linguagem (LLM).

É pesquisa, não produto. Operação real e uso por produtores podem ser estudados,
mas sempre como objeto de pesquisa.

## Para quem

- A equipe do projeto (Pedro, Yuri, André e quem entrar).
- Outros pesquisadores que queiram reutilizar a bancada.
- Revisores que precisem reproduzir resultados publicados.

Produtores rurais **não** são público direto.

## Objetivos

1. **Reprodutibilidade**: qualquer resultado publicado pode ser refeito a partir
   do repositório.
2. **Extensibilidade**: novos controladores, fazendas e fontes de dados entram
   sem reescrever o que já existe.
3. **Uso por agentes de IA**: o repositório é navegável, documentado e
   operável por agentes (Claude e outros), inclusive pela LLM revisora.

## Frentes de pesquisa (todas principais)

1. **Comparação de controladores**: RL multiagente (IQL), regras, SA, LLM, sem
   agente e regra da planilha, sob a mesma física e os mesmos dados.
2. **LLM como revisora do ambiente**: via MCP, a LLM analisa resultados e propõe
   mudanças em agentes, hiperparâmetros, recompensas e limites, que são testadas
   e registradas.
3. **Generalização**: outras fazendas e cenários gerados pelo FEMS.
4. **Extensões do artigo**: tarifa dinâmica, horizonte multi-dia com previsão,
   DQN, LLM mudando o objetivo sem retreinar.

## Componentes principais

| Componente | Papel |
|---|---|
| Simulador (física) | Bateria com SoC, cargas, cortes, limite de conexão, custo. Fonte única de física controlável. |
| FEMS (copiado intacto, ver `src/fems/ORIGEM.md`) | Gera o cenário: fazenda, cargas nominais, geração, clima e tarifa. Não controla nada. |
| Fontes de dados | FEMS (gerado na hora) e bases locais por caminho configurado, fora do repositório (ex.: a base da Fazenda Buritis; ver a pergunta 1 do diagnóstico sobre a planilha v8). Troca de base e de divisão treino/validação/teste por configuração. |
| Controladores | Implementações de um contrato comum, avaliadas num laço único. |
| Servidor MCP | Expõe a bancada a LLMs (revisora, decisora) e aos agentes de desenvolvimento. |
| Dashboard | Ferramenta de pesquisa para explorar e alterar parâmetros do ambiente e acompanhar experimentos. Planejamento próprio (etapa 7). |

## Métricas de sucesso

- Qualquer tabela de resultado é reproduzida com **um comando**.
- Um controlador ou uma fazenda nova entra **sem mexer no laço de avaliação**.
- A LLM revisora **propõe e testa** uma mudança no ambiente sozinha, com registro.

## Restrições

- Repositório público: nenhum dado real, segredo ou caminho pessoal versionado.
  A base da Buritis é lida de um caminho local configurado.
- Idioma: português em código, documentação, planos e relatórios.
- Física controlável só no simulador; o FEMS fornece apenas dados exógenos.

## Fora do escopo (por enquanto)

- Entregar um produto para produtores.
- Manter a API, o banco e o front do FEMS (continuam no repositório do André).
