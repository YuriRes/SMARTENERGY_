"""Modelos de entrada e saída das operações (Pydantic).

São eles que viram o esquema do OpenAPI (cliente TypeScript do dashboard) e o
esquema das ferramentas MCP.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

# ── Runs ──────────────────────────────────────────────────────


class ResumoControlador(BaseModel):
    """Médias diárias de um controlador no período avaliado."""

    custo_r_dia: float
    rede_kwh_dia: float
    violacoes_soc_dia: float
    reward_dia: float


class ResumoRun(BaseModel):
    run_id: str
    origem: Literal["local", "arquivado"]
    criado_em: str | None = None
    rotulo: str = ""
    favorito: bool = False
    n_episodios: int | None = None
    duracao_s: float | None = None
    custo_final: float | None = None
    melhor_custo_medio: float | None = None
    fonte_dados: str | None = None
    seed: int | None = None
    commit: str | None = None
    sujo: bool | None = None
    citavel: bool | None = None
    avaliacao: dict[str, ResumoControlador] | None = Field(
        default=None, description="Chaves: sem_agente, heuristico, rl (de avaliacao.json)."
    )
    periodo_avaliado: str | None = None


class CurvaDeAprendizado(BaseModel):
    episodio: list[int]
    reward: list[float] | None = None
    custo: list[float] | None = None
    epsilon: list[float] | None = None
    episodios_por_ponto: int
    n_episodios: int


class DetalheRun(BaseModel):
    resumo: ResumoRun
    meta: dict
    avaliacao: dict | None = None
    curva: CurvaDeAprendizado | None = None
    arquivos: list[str]


class ListaRuns(BaseModel):
    runs: list[ResumoRun]


class EntradaRun(BaseModel):
    run_id: str


class EntradaAtualizarRun(BaseModel):
    run_id: str
    rotulo: str | None = None
    favorito: bool | None = None


# ── Jobs ──────────────────────────────────────────────────────

TipoJob = Literal["treino", "avaliacao", "testes"]
EstadoJob = Literal["na_fila", "rodando", "concluido", "falhou", "cancelado", "interrompido"]


class ParametrosJob(BaseModel):
    """Parâmetros aceitos pelos jobs. Cada um vira um argumento do ``main.py``."""

    config: str | None = Field(
        default=None, description="Arquivo .toml dentro de configs/ (ex.: rapido.toml)."
    )
    seed: int | None = Field(default=None, ge=0)
    fonte: str | None = None
    fazenda: str | None = Field(default=None, pattern=r"^[A-Za-z0-9_\-]{1,32}$")
    divisao: str | None = None
    run_id: str | None = Field(
        default=None,
        description="Só para avaliação: run a reavaliar.",
        pattern=r"^[A-Za-z0-9_.\-]{1,80}$",
    )


class EntradaCriarJob(BaseModel):
    tipo: TipoJob
    parametros: ParametrosJob = Field(default_factory=ParametrosJob)


class Job(BaseModel):
    job_id: str
    tipo: TipoJob
    parametros: ParametrosJob
    estado: EstadoJob
    comando: list[str]
    criado_em: str
    iniciado_em: str | None = None
    terminado_em: str | None = None
    pid: int | None = None
    codigo_saida: int | None = None
    run_id: str | None = Field(default=None, description="Run criado ou avaliado pelo job.")
    erro: str | None = None


class ListaJobs(BaseModel):
    jobs: list[Job]


class EntradaJob(BaseModel):
    job_id: str


class EntradaLogJob(BaseModel):
    job_id: str
    desde: int = Field(default=0, ge=0, description="Posição (bytes) a partir da qual ler o log.")


class TrechoLog(BaseModel):
    job: Job
    texto: str
    proximo: int = Field(description="Posição a passar em `desde` na próxima leitura.")


# ── Opções para formulários ───────────────────────────────────


class OpcoesExperimento(BaseModel):
    configs: list[str]
    fontes: list[str]
    divisoes: list[str]
