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
    arquivado: bool = Field(default=False, description="Há cópia em resultados/runs (git).")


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


class EntradaDia(BaseModel):
    run_id: str
    dia: int = Field(ge=0, description="Índice do dia na avaliação (0 = primeiro).")


class EntradaMaquina(BaseModel):
    run_id: str
    maquina: str


class ResumoDia(BaseModel):
    dia: int
    data: str
    custos: dict[str, float] = Field(description="Custo do dia (R$) por controlador.")


class DiasRun(BaseModel):
    dias: list[ResumoDia]
    maquinas: list[str]


class DiaRun(BaseModel):
    dia: int
    data: str
    controladores: dict[str, dict[str, list[float]]] = Field(
        description="Por controlador: série horária (24 valores) de cada grandeza."
    )
    demanda_nominal: list[float] = Field(description="Demanda nominal somada das cargas (kW).")


class MaquinaRun(BaseModel):
    maquina: str
    datas: list[str]
    demanda_nominal: list[list[float]] = Field(description="kW nominal, dia × hora.")
    perfil_demanda: list[float]
    perfil_consumo: dict[str, list[float]] = Field(
        description="kW médio por hora, por controlador."
    )
    consumo_diario: dict[str, list[float]] = Field(description="kWh por dia, por controlador.")


class ArquivosGerados(BaseModel):
    run_id: str
    pasta: str
    arquivos: list[str]


class Ok(BaseModel):
    ok: bool = True
    mensagem: str = ""


# ── Jobs ──────────────────────────────────────────────────────

TipoJob = Literal["treino", "avaliacao", "testes", "protocolo"]
ScriptProtocolo = Literal["avaliar_controladores", "braco_sa", "agregar"]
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
    script: ScriptProtocolo | None = Field(
        default=None, description="Só para protocolo: script de scripts/protocolo (Tabela II)."
    )
    n_dias: int | None = Field(
        default=None, ge=1, le=92, description="Só para protocolo braco_sa: dias de teste (até 92)."
    )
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


class EntradaLote(BaseModel):
    tipo: TipoJob = "treino"
    parametros: ParametrosJob = Field(default_factory=ParametrosJob)
    seeds: list[int] = Field(min_length=1, max_length=20, description="Um job por seed.")


class EntradaJob(BaseModel):
    job_id: str


class EntradaLogJob(BaseModel):
    job_id: str
    desde: int = Field(default=0, ge=0, description="Posição (bytes) a partir da qual ler o log.")


class TrechoLog(BaseModel):
    job: Job
    texto: str
    proximo: int = Field(description="Posição a passar em `desde` na próxima leitura.")


# ── Configuração e controladores ──────────────────────────────


class ParametroConfig(BaseModel):
    nome: str
    tipo: Literal["int", "float"]
    padrao: float
    secao: str
    pagina: Literal["ambiente", "controladores"]
    descricao: str = ""
    nota: str = ""


class EsquemaConfig(BaseModel):
    parametros: list[ParametroConfig]
    chaves_dados: list[str]


class EntradaConfig(BaseModel):
    nome: str = Field(description="Nome do arquivo em configs/ (com ou sem .toml).")


class ArquivoConfig(BaseModel):
    nome: str
    valores: dict[str, float] = Field(description="Só os parâmetros que o arquivo muda.")
    dados: dict[str, str | int] = Field(default_factory=dict, description="Seção [dados].")
    descricao: str = ""


class EntradaSalvarConfig(BaseModel):
    nome: str
    valores: dict[str, float]
    dados: dict[str, str | int] | None = None
    descricao: str = ""


class ParametroControlador(BaseModel):
    nome: str
    valor: str
    editavel_na_config: bool = Field(
        description="True: muda pela config; False: só por proposta de código."
    )
    descricao: str = ""


class Controlador(BaseModel):
    nome: str
    descricao: str
    parametros: list[ParametroControlador]
    como_rodar: str


class ListaControladores(BaseModel):
    controladores: list[Controlador]


# ── Opções para formulários ───────────────────────────────────


class OpcoesExperimento(BaseModel):
    configs: list[str]
    scripts_protocolo: list[str]
    fontes: list[str]
    divisoes: list[str]
