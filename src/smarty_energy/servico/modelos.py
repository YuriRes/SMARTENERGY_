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


class InfoDivisao(BaseModel):
    """Uma divisão treino/validação/teste, com os meses de cada conjunto."""

    nome: str
    resumo: str  # ex.: "treino jan–ago · validação set · teste out–dez"
    descricao: str


class OpcoesExperimento(BaseModel):
    configs: list[str]
    scripts_protocolo: list[str]
    fontes: list[str]
    divisoes: list[str]
    divisoes_detalhe: list[InfoDivisao]


# ── Dados e fazendas (FEMS) ───────────────────────────────────
# Formatos espelham os da API do FEMS, para reaproveitar as telas do fems-ui.

Porte = Literal["Pequena", "Média", "Grande"]


class EquipamentoFEMS(BaseModel):
    id: str
    area: str
    equipamento: str
    potencia_kw: float
    qtd_peq: float
    qtd_med: float
    qtd_grande: float
    perfil_horario: list[float]


class GeradorFEMS(BaseModel):
    id: str
    tipo: str
    pot_nominal_kwp: float
    eficiencia_pct: float
    ref_conversao: float
    gen_max_kw: float
    gen_min_kw: float


class TarifaHoraFEMS(BaseModel):
    hora: int
    preco_kwh: float
    tipo: str


class CatalogoFEMS(BaseModel):
    """Catálogo padrão do FEMS (só leitura: mudar muda os dados de referência)."""

    equipamentos: list[EquipamentoFEMS]
    geracoes: list[GeradorFEMS]
    tarifa_nome: str
    tarifa: list[TarifaHoraFEMS]


class OverrideFEMS(BaseModel):
    equipamento_id: str
    qtd: float | None = Field(default=None, ge=0)
    potencia_kw: float | None = Field(default=None, gt=0)


class CargaFEMS(BaseModel):
    carga: str
    tipo: str
    cons_max_kw: float
    cons_min_kw: float
    status: str


class EntradaFazenda(BaseModel):
    nome: str = Field(min_length=1, max_length=150)
    tamanho_ha: float = Field(gt=0)
    tipo: Porte
    tem_escritorio: bool = True
    tem_cozinha: bool = True
    tem_quarto: bool = True
    tem_irrigacao: bool = True
    id_solar: str | None = None
    id_eolica: str | None = None
    id_bateria: str | None = "BAT-001"
    seed: int = Field(default=20250101, ge=0)
    ano: int = Field(default=2025, ge=1970, le=9999)
    overrides: list[OverrideFEMS] = Field(default_factory=list)


class Fazenda(EntradaFazenda):
    id: str
    tarifa: str = "AZUL_HOROSSAZONAL"
    referencia: bool = Field(description="True para FAZ-001/FAZ-002 (não podem ser apagadas).")
    cargas: list[CargaFEMS]


class ListaFazendas(BaseModel):
    fazendas: list[Fazenda]


class EntradaIdFazenda(BaseModel):
    id: str


class ResumoMesFEMS(BaseModel):
    id_fazenda: str
    mes: int
    consumo_kwh: float
    geracao_kwh: float
    saldo_rede_kwh: float
    custo_total_rs: float
    custo_ponta_rs: float
    custo_fora_ponta_rs: float
    bateria_descarga_kwh: float
    saldo_liquido_kwh: float


class ItemRankingFEMS(BaseModel):
    area: str
    equipamento_id: str
    equipamento: str
    kwh_ano: float
    pct_area: float
    custo_ano: float


class SimulacaoFazenda(BaseModel):
    """Resultado anual do FEMS para a fazenda: resumo mensal e ranking de equipamentos."""

    resumo: list[ResumoMesFEMS]
    ranking: dict[str, list[ItemRankingFEMS]]


class EntradaSerieFazenda(BaseModel):
    id: str
    mes: int = Field(ge=1, le=12)


class FaturaHoraFEMS(BaseModel):
    id_fazenda: str
    data_hora: str
    mes: int
    hora: int
    consumo_kwh: float
    geracao_kwh: float
    saldo_rede_kwh: float
    tarifa_rs: float
    custo_rs: float
    tipo_horario: str
    bateria_descarga_kwh: float
    saldo_liquido_kwh: float


class SerieFazenda(BaseModel):
    horas: list[FaturaHoraFEMS]


class EntradaDataset(BaseModel):
    id: str
    ano: int | None = Field(default=None, description="Padrão: o do cadastro.")
    seed: int | None = Field(default=None, description="Padrão: a do cadastro.")


class Dataset(BaseModel):
    """Dataset Parquet gerado (mesmo formato de dados/fems_faz_002)."""

    caminho: str = Field(description="Relativo à raiz; use com a fonte fems-parquet.")
    arquivos: list[str]
    dias: int


# ── Propostas (D7) ────────────────────────────────────────────


class EntradaProposta(BaseModel):
    """Mudança sugerida. Config: `valores` sobre `config_base`, gravada como `config_nome`.
    Código: `diff` unificado relativo à raiz do repositório (vira branch ao aprovar)."""

    titulo: str = Field(min_length=3, max_length=120)
    justificativa: str = Field(
        min_length=10, description="Por quê, com a evidência (run, números)."
    )
    tipo: Literal["config", "codigo"]
    config_base: str | None = Field(default=None, description="Config de configs/ usada de base.")
    config_nome: str | None = Field(default=None, description="Nome da config nova (tipo config).")
    valores: dict[str, float] | None = Field(default=None, description="Parâmetros que mudam.")
    dados: dict[str, str | int] | None = None
    diff: str | None = Field(default=None, description="Diff unificado (tipo codigo).")


class Proposta(EntradaProposta):
    id: str
    criada_em: str
    estado: Literal["pendente", "aprovada", "rejeitada"]
    origem: str = Field(default="", description="Sessão de LLM que criou, se houver.")
    resultado: str = Field(default="", description="Config gravada, branch criado ou motivo.")


class ListaPropostas(BaseModel):
    propostas: list[Proposta]


class EntradaIdProposta(BaseModel):
    id: str


class EntradaRejeitar(BaseModel):
    id: str
    motivo: str = ""


# ── LLM (chat e revisora) ─────────────────────────────────────


class ProvedorLLM(BaseModel):
    nome: Literal["openai-compativel", "openai", "anthropic", "gemini"]
    disponivel: bool
    modelo_padrao: str
    como_configurar: str


class OpcoesLLM(BaseModel):
    provedores: list[ProvedorLLM]
    objetivo_revisora: str


class EntradaIniciarLLM(BaseModel):
    provedor: Literal["openai-compativel", "openai", "anthropic", "gemini"]
    modelo: str | None = None
    modo: Literal["chat", "revisora"] = "chat"
    mensagem: str = Field(min_length=1)


class EventoLLM(BaseModel):
    tipo: Literal["usuario", "assistente", "ferramenta", "resultado", "erro", "fim"]
    texto: str
    nome: str = ""
    hora: str


class SessaoLLM(BaseModel):
    id: str
    provedor: str
    modelo: str
    modo: str
    criada_em: str
    estado: Literal["rodando", "aguardando", "erro", "parada"]
    titulo: str


class ListaSessoesLLM(BaseModel):
    sessoes: list[SessaoLLM]


class EntradaLerLLM(BaseModel):
    id: str
    desde: int = Field(default=0, ge=0, description="Índice do primeiro evento a devolver.")


class TrechoLLM(BaseModel):
    sessao: SessaoLLM
    eventos: list[EventoLLM]
    proximo: int


class EntradaMensagemLLM(BaseModel):
    id: str
    mensagem: str = Field(min_length=1)


class EntradaIdLLM(BaseModel):
    id: str


class EntradaEsperarJob(BaseModel):
    job_id: str
    timeout_s: int = Field(default=600, ge=1, le=3600)
