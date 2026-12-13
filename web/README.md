# Front do dashboard da bancada

Front React do dashboard único (etapa 10). Fala só com o servidor da bancada
(`python -m smarty_energy.api`, porta 8020). Como rodar e testar:
[`docs/guias/dashboard.md`](../docs/guias/dashboard.md). Regras para quem mexe aqui:
[`AGENTS.md`](./AGENTS.md). Origem do código: [`ORIGEM.md`](./ORIGEM.md).

| Comando | O quê |
|---|---|
| `npm install` | Instala as dependências (uma vez) |
| `npm run dev` | Front em modo desenvolvimento (http://localhost:5173, recarrega ao salvar) |
| `npm run build` | Confere os tipos e gera `dist/`, que o servidor Python passa a servir em http://127.0.0.1:8020 |
| `npm run lint` | oxlint |
| `npm run gerar-cliente` | Regera os tipos da API a partir do servidor Python |
