# Rodar o dashboard da bancada

O dashboard (etapa 10) tem duas partes que rodam na sua máquina:

- **servidor Python** (`python -m smarty_energy.api`, porta 8020): a API das operações em
  `/api`, as mesmas operações como ferramentas MCP em `/mcp/`, a documentação interativa em
  `/docs` e a fila de jobs;
- **front React** (`web/`): as telas. Depois de compilado (`npm run build`), o próprio servidor
  Python o serve em http://127.0.0.1:8020.

Telas: Início, Ambiente, Controladores, Experimentos, Jobs e Resultados (detalhe, explorar
dia, máquinas, exportar para artigo e arquivar no git). Plano completo em
`docs/plano/etapa-10-dashboard.md`.

## Pré-requisitos

- Python 3.11 ou mais novo, e Git.
- Node.js 20 ou mais novo (inclui o `npm`).

## Primeira vez (Windows, PowerShell)

```powershell
cd "C:\caminho\para\a\pasta"
git clone https://github.com/YuriRes/SMARTENERGY_.git
cd SMARTENERGY_
git checkout etapa-10/dashboard-fase1

python -m venv .venv
.\.venv\Scripts\Activate.ps1        # se o Windows bloquear: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt
pip install -e .

cd web
npm install
npm run build
cd ..
```

No Linux ou na Spark é igual, trocando a ativação por `source .venv/bin/activate`.

## Rodar

```powershell
.\.venv\Scripts\Activate.ps1
python -m smarty_energy.api
```

Abra http://127.0.0.1:8020. Para parar, `Ctrl+C` no terminal. Um job que já estava
rodando **continua** rodando; ao subir o servidor de novo, ele reaparece na tela.

## Roteiro de teste (5 minutos)

1. **Experimentos** → tipo *Treino*, config `rapido.toml` → *Pôr na fila*. O log aparece ao vivo
   e o treino de 3.000 episódios termina em segundos ou poucos minutos.
2. Ponha um segundo treino na fila enquanto o primeiro roda: ele fica *na fila* e começa sozinho.
3. Ponha um job *Testes* e clique em *Cancelar*: o estado vira *cancelado*.
4. **Resultados** → marque o run novo: avaliação por controlador (sem agente, heurístico, RL),
   curva de aprendizado e rastreio (seed, commit, config).
5. Marque dois ou três runs: comparação lado a lado e curvas sobrepostas.
6. Dê um rótulo e uma estrela a um run. Num run antigo sem avaliação, use *Avaliar agora*.
7. Com um run marcado, abra as abas **Explorar dia** (custo, SoC, origem da energia e consumo
   hora a hora; começa no dia em que o RL mais ganhou do heurístico) e **Máquinas** (demanda
   nominal dia × hora, perfil horário e consumo diário de cada máquina).
8. Aba **Exportar e arquivar**: *Gerar arquivos* cria figuras PNG/PDF, tabela CSV/LaTeX e
   `origem.json` em `outputs/runs/<id>/exportado/`, com links para baixar. *Arquivar* copia o
   run leve para `resultados/runs/<id>/` (para commitar).
9. **Início** mostra o job ativo e os últimos runs.
10. Opcional: http://127.0.0.1:8020/docs lista as operações; um cliente MCP (ex.: Claude Code)
   pode usar `http://127.0.0.1:8020/mcp/` com transporte HTTP.

Os jobs ficam em `outputs/jobs/<id>/` (`job.json` e `saida.log`) e os runs em
`outputs/runs/<id>/`, os dois fora do git.

## Mudar o ambiente e os hiperparâmetros

1. **Ambiente**: abra uma config (ou parta dos padrões), mude por exemplo `bateria_cap_kwh`,
   escolha a base e a divisão em *[dados]*, dê um nome e *Salvar*. O arquivo vai para
   `configs/<nome>.toml`, só com o que muda.
2. **Controladores**: veja cada controlador e os parâmetros; os do RL (IQL) são editados no
   mesmo arquivo. Parâmetros marcados "proposta de código" (SA, regras) não mudam por config.
3. **Experimentos**: escolha a config salva, uma ou várias seeds (`11, 29, 47` = três jobs) e
   ponha na fila. O protocolo da Tabela II (`avaliar_controladores`, `braco_sa`, `agregar`)
   também roda daqui.

## Criar uma fazenda e treinar nela

1. **Dados e fazendas** → *Nova fazenda*: porte, tamanho, áreas, geradores do catálogo e,
   se quiser, ajustes de quantidade ou potência por equipamento. Ela vira
   `configs/fazendas/FAZ-NNN.json` (commite se for usar num experimento citável).
2. *Abrir* mostra o ano simulado pelo FEMS (custo mensal, consumo × geração, cargas e
   ranking de equipamentos); *Série horária* mostra a fatura hora a hora por mês.
3. *Treinar nesta fazenda* abre Experimentos com a fonte `fems` e a fazenda preenchidas.
   *Gerar dataset* grava os Parquet em `outputs/datasets/` (fonte `fems-parquet`).
4. O **Catálogo** (botão na mesma tela) é só leitura: equipamentos, geradores e tarifa Azul.

## LLM e propostas

1. No `.env`, configure ao menos um provedor: `LLM_BASE_URL` e `LLM_MODEL` (vLLM ou outro
   endpoint compatível com OpenAI), `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` ou `GEMINI_API_KEY`.
   Reinicie o servidor depois de mudar o `.env`.
2. **LLM** → escolha provedor, modelo e modo. *chat* responde perguntas usando as operações
   da bancada; *revisora* já vem com um objetivo: olhar os runs, rodar o que precisar e
   terminar com uma proposta. A conversa mostra cada ferramenta chamada e o resultado.
3. **Propostas** → aprove ou rejeite. Config aprovada vira `configs/<nome>.toml` (use em
   Experimentos). Código aprovado vira o branch local `proposta/<id>`: revise com
   `git diff main...proposta/<id>`, rode os testes e abra o PR se fizer sentido.

## Mexer no front

Com o servidor Python rodando, em outro terminal:

```powershell
cd web
npm run dev
```

Abra http://localhost:5173: o front recarrega a cada arquivo salvo e fala com o servidor
na porta 8020. Para apontar para outro servidor (ex.: a Spark por túnel):
`$env:BANCADA_API="http://127.0.0.1:9020"; npm run dev`.

### Criar uma página nova

1. Crie `web/src/paginas/<nome>/` com o componente da tela e um `pagina.ts`:

   ```ts
   import { Settings } from 'lucide-react'

   import type { Pagina } from '../registro'
   import { MinhaPage } from './MinhaPage'

   const pagina: Pagina = { nome: 'Minha', rota: '/minha', icone: Settings, posicao: 30, componente: MinhaPage }
   export default pagina
   ```

2. Pronto: o menu e a rota aparecem sozinhos. Os dados vêm de `chamar('<operacao>', entrada)`.

### Criar uma operação nova (Python)

1. Em `src/smarty_energy/servico/operacoes.py`, escreva uma função com um único parâmetro
   `entrada` (modelo Pydantic de `servico/modelos.py`), retorno Pydantic, docstring em
   português e o decorador `@operacao("leitura" | "escrita" | "job")`.
2. Ela aparece sozinha em `POST /api/op/<nome>` e como ferramenta MCP.
3. Regere os tipos do front: `cd web; npm run gerar-cliente`.

## Problemas comuns

| Sintoma | O que fazer |
|---|---|
| Tela diz "Não foi possível falar com a API" | O servidor Python não está rodando (ou está em outra porta). |
| http://127.0.0.1:8020 mostra JSON 404 em vez das telas | Falta compilar o front: `cd web; npm run build`. |
| Porta 8020 ocupada | `python -m smarty_energy.api --porta 8030` (e `BANCADA_API` no `npm run dev`). |
| Job *interrompido* | O processo sumiu sem gravar o código de saída (ex.: máquina desligada). Veja o `saida.log`. |
