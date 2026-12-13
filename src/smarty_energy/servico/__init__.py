"""Camada de serviço da bancada (etapa 10).

Toda ação do dashboard e dos agentes de IA é uma *operação* registrada aqui
(``operacoes.py``). Os adaptadores HTTP (FastAPI) e MCP são gerados a partir do
mesmo registro, de modo que o dashboard não calcula nada por conta própria.

Fase 10.1: só runs (``repositorio_runs.py``) e jobs (``jobs.py``).
"""
