"""Registro de operações: a "porta única" do plano da etapa 10 (D4).

Cada operação é uma função tipada (entrada e saída em Pydantic), com docstring em
português e uma marca de efeito (``leitura``, ``escrita`` ou ``job``). Os adaptadores
HTTP (``api/app.py``) e MCP são gerados a partir de ``REGISTRO``: uma operação nova
aparece nos dois sem código extra.
"""

from __future__ import annotations

import inspect
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal, get_args

from pydantic import BaseModel

from .. import simulated_annealing
from ..config import _CHAVES_DADOS, BOMBA_HORAS_ON, TETOS_KW
from ..controladores import CONTROLADORES
from ..dados import FONTES
from ..divisoes import DIVISOES
from . import analise, configuracoes, exportar, fems, llm
from .jobs import FilaDeJobs, listar_configs
from .llm import SessoesLLM
from .modelos import (
    ArquivoConfig,
    ArquivosGerados,
    CatalogoFEMS,
    Controlador,
    Dataset,
    DetalheRun,
    DiaRun,
    DiasRun,
    EntradaAtualizarRun,
    EntradaConfig,
    EntradaCriarJob,
    EntradaDataset,
    EntradaDia,
    EntradaEsperarJob,
    EntradaFazenda,
    EntradaIdFazenda,
    EntradaIdLLM,
    EntradaIdProposta,
    EntradaIniciarLLM,
    EntradaJob,
    EntradaLerLLM,
    EntradaLogJob,
    EntradaLote,
    EntradaMaquina,
    EntradaMensagemLLM,
    EntradaProposta,
    EntradaRejeitar,
    EntradaRun,
    EntradaSalvarConfig,
    EntradaSerieFazenda,
    EsquemaConfig,
    Fazenda,
    InfoDivisao,
    Job,
    ListaControladores,
    ListaFazendas,
    ListaJobs,
    ListaPropostas,
    ListaRuns,
    ListaSessoesLLM,
    MaquinaRun,
    Ok,
    OpcoesExperimento,
    OpcoesLLM,
    ParametroConfig,
    ParametroControlador,
    Proposta,
    ProvedorLLM,
    ResumoRun,
    ScriptProtocolo,
    SerieFazenda,
    SessaoLLM,
    SimulacaoFazenda,
    TrechoLLM,
    TrechoLog,
)
from .propostas import Propostas
from .repositorio_runs import RepositorioDeRuns

# "aprovacao": só pela tela; fica fora do MCP e da LLM (D7).
Efeito = Literal["leitura", "escrita", "job", "aprovacao"]


@dataclass(frozen=True)
class Operacao:
    nome: str
    funcao: Callable
    efeito: Efeito
    entrada: type[BaseModel] | None
    saida: type[BaseModel]
    descricao: str


REGISTRO: dict[str, Operacao] = {}


def operacao(efeito: Efeito):
    """Registra a função como operação. Aceita no máximo um parâmetro, ``entrada``."""

    def registrar(funcao: Callable) -> Callable:
        assinatura = inspect.signature(funcao, eval_str=True)
        params = list(assinatura.parameters.values())
        if len(params) > 1 or (params and params[0].name != "entrada"):
            raise TypeError(f"{funcao.__name__}: use um único parâmetro 'entrada'.")
        REGISTRO[funcao.__name__] = Operacao(
            nome=funcao.__name__,
            funcao=funcao,
            efeito=efeito,
            entrada=params[0].annotation if params else None,
            saida=assinatura.return_annotation,
            descricao=inspect.cleandoc(funcao.__doc__ or ""),
        )
        return funcao

    return registrar


# ── Estado do servidor (um repositório e uma fila por processo) ─────

repositorio = RepositorioDeRuns()
fila = FilaDeJobs()


# ── Runs ─────────────────────────────────────────────────────────


@operacao("leitura")
def listar_runs() -> ListaRuns:
    """Lista os runs locais (outputs/runs) e arquivados (resultados/runs), do mais novo ao mais antigo."""
    return ListaRuns(runs=repositorio.listar())


@operacao("leitura")
def ler_run(entrada: EntradaRun) -> DetalheRun:
    """Lê um run: metadados, rastreio, avaliação por controlador e curva de aprendizado."""
    return repositorio.ler(entrada.run_id)


@operacao("escrita")
def atualizar_run(entrada: EntradaAtualizarRun) -> ResumoRun:
    """Muda o rótulo e/ou o favorito de um run local."""
    return repositorio.atualizar(entrada.run_id, entrada.rotulo, entrada.favorito)


@operacao("escrita")
def apagar_run(entrada: EntradaRun) -> Ok:
    """Apaga um run local (outputs/runs). Não mexe em runs arquivados no git."""
    repositorio.apagar(entrada.run_id)
    return Ok(mensagem=f"Run {entrada.run_id} apagado.")


@operacao("leitura")
def listar_dias_run(entrada: EntradaRun) -> DiasRun:
    """Dias da avaliação do run, com o custo diário de cada controlador, e as máquinas disponíveis."""
    _, pasta = repositorio.pasta(entrada.run_id)
    trace = analise.ler_trace(pasta)
    return DiasRun(dias=analise.resumo_dias(trace), maquinas=list(analise.MAQUINAS))


@operacao("leitura")
def explorar_dia(entrada: EntradaDia) -> DiaRun:
    """Hora a hora de um dia da avaliação: custo, geração, consumo, SoC, origem da energia e ações."""
    _, pasta = repositorio.pasta(entrada.run_id)
    return DiaRun(**analise.dia(analise.ler_trace(pasta), entrada.dia))


@operacao("leitura")
def analisar_maquina(entrada: EntradaMaquina) -> MaquinaRun:
    """Uma máquina na avaliação: demanda nominal dia × hora, perfil horário e consumo diário."""
    _, pasta = repositorio.pasta(entrada.run_id)
    return MaquinaRun(**analise.maquina(analise.ler_trace(pasta), entrada.maquina))


@operacao("escrita")
def exportar_run(entrada: EntradaRun) -> ArquivosGerados:
    """Gera figuras (PNG e PDF) e tabelas (CSV e LaTeX) do run para artigo, com origem.json."""
    _, pasta = repositorio.pasta(entrada.run_id)
    arquivos = exportar.exportar(pasta)
    return ArquivosGerados(
        run_id=entrada.run_id, pasta=str(pasta / exportar.PASTA), arquivos=arquivos
    )


@operacao("escrita")
def arquivar_run(entrada: EntradaRun) -> ArquivosGerados:
    """Copia as partes leves de um run local para resultados/runs/<run_id>/, para versionar no git.

    Depois é só commitar a pasta. Nenhum arquivo passa de 1 MB.
    """
    arquivos = repositorio.arquivar(entrada.run_id)
    return ArquivosGerados(
        run_id=entrada.run_id,
        pasta=str(repositorio.dir_arquivado / entrada.run_id),
        arquivos=arquivos,
    )


# ── Jobs ─────────────────────────────────────────────────────────


@operacao("leitura")
def opcoes_experimento() -> OpcoesExperimento:
    """Opções válidas para montar um job: configs de configs/, fontes de dados e divisões."""
    return OpcoesExperimento(
        configs=listar_configs(),
        fontes=sorted(FONTES),
        divisoes=list(DIVISOES),
        divisoes_detalhe=[
            InfoDivisao(nome=n, resumo=d.resumo, descricao=d.descricao) for n, d in DIVISOES.items()
        ],
        scripts_protocolo=list(get_args(ScriptProtocolo)),
    )


@operacao("job")
def criar_job(entrada: EntradaCriarJob) -> Job:
    """Põe um job na fila: treino (main.py), avaliação de um run (main.py --run) ou testes (pytest).

    Um job roda por vez; os demais esperam na fila.
    """
    return fila.criar(entrada.tipo, entrada.parametros)


@operacao("job")
def criar_lote(entrada: EntradaLote) -> ListaJobs:
    """Põe na fila um job por seed, com os mesmos parâmetros (ex.: treino com 5 seeds)."""
    jobs = [
        fila.criar(entrada.tipo, entrada.parametros.model_copy(update={"seed": s}))
        for s in entrada.seeds
    ]
    return ListaJobs(jobs=jobs)


@operacao("leitura")
def listar_jobs() -> ListaJobs:
    """Lista os jobs, do mais novo ao mais antigo, com o estado de cada um."""
    return ListaJobs(jobs=fila.listar())


@operacao("leitura")
def ler_log_job(entrada: EntradaLogJob) -> TrechoLog:
    """Lê o job e o trecho do log a partir da posição `desde` (para acompanhar ao vivo)."""
    return fila.log(entrada.job_id, entrada.desde)


@operacao("job")
def cancelar_job(entrada: EntradaJob) -> Job:
    """Cancela um job na fila ou em execução (encerra o processo e os filhos)."""
    return fila.cancelar(entrada.job_id)


# ── Configuração (Ambiente e Controladores) ──────────────────────


@operacao("leitura")
def esquema_config() -> EsquemaConfig:
    """Todos os parâmetros da config tipada (tipo, padrão, seção, descrição) e as chaves de [dados]."""
    return EsquemaConfig(
        parametros=[ParametroConfig(**p) for p in configuracoes.esquema()],
        chaves_dados=sorted(_CHAVES_DADOS),
    )


@operacao("leitura")
def ler_config(entrada: EntradaConfig) -> ArquivoConfig:
    """Lê um arquivo de configs/: os parâmetros que ele muda e a seção [dados]."""
    return ArquivoConfig(**configuracoes.ler(entrada.nome))


@operacao("escrita")
def salvar_config(entrada: EntradaSalvarConfig) -> ArquivoConfig:
    """Grava configs/<nome>.toml com os parâmetros diferentes do padrão e a seção [dados].

    Valida nomes e tipos como o main.py. É o arquivo usado por um job com essa config.
    """
    return ArquivoConfig(
        **configuracoes.salvar(entrada.nome, entrada.valores, entrada.dados, entrada.descricao)
    )


@operacao("leitura")
def listar_controladores() -> ListaControladores:
    """Controladores do registro, com os parâmetros de cada um e se mudam por config ou por código."""
    treino = [p for p in configuracoes.esquema() if p["pagina"] == "controladores"]
    sa_simples = {
        k: v for k, v in simulated_annealing.SA.items() if isinstance(v, (int, float, str, bool))
    }
    params: dict[str, list[ParametroControlador]] = {
        "rl": [
            ParametroControlador(
                nome=p["nome"],
                valor=str(p["padrao"]),
                editavel_na_config=True,
                descricao=p["descricao"],
            )
            for p in treino
        ],
        "regras": [
            ParametroControlador(
                nome="TETOS_KW",
                valor=str(TETOS_KW),
                editavel_na_config=False,
                descricao="teto de consumo por decisão do gerente (config.py)",
            ),
            ParametroControlador(
                nome="BOMBA_HORAS_ON",
                valor=str(sorted(BOMBA_HORAS_ON)),
                editavel_na_config=False,
                descricao="horas fixas da bomba de captação (config.py)",
            ),
        ],
        "plano": [
            ParametroControlador(nome=k, valor=str(v), editavel_na_config=False)
            for k, v in sa_simples.items()
        ],
    }
    como = {
        "sem-agente": "Entra em toda avaliação (main.py) como referência.",
        "regras": "Entra em toda avaliação (main.py) como heurístico.",
        "rl": "Treino em Experimentos (job treino); a física e a recompensa vêm da tela Ambiente.",
        "llm": "Protocolo da Tabela II (scripts/protocolo/braco_mcp.py); modelo e endpoint no .env.",
        "plano": "Plano do SA (previsão perfeita): Experimentos → protocolo braco_sa.",
    }
    return ListaControladores(
        controladores=[
            Controlador(
                nome=nome,
                descricao=(cls.__doc__ or "").strip().splitlines()[0],
                parametros=params.get(nome, []),
                como_rodar=como.get(nome, ""),
            )
            for nome, cls in CONTROLADORES.items()
        ]
    )


# ── Dados e fazendas (FEMS) ──────────────────────────────────────


@operacao("leitura")
def catalogo_fems() -> CatalogoFEMS:
    """Catálogo padrão do FEMS: equipamentos (com perfil horário), geradores e tarifa Azul."""
    return CatalogoFEMS(**fems.catalogo())


@operacao("leitura")
def listar_fazendas() -> ListaFazendas:
    """Fazendas de referência (FAZ-001, FAZ-002) e as criadas no dashboard, com as cargas instanciadas."""
    return ListaFazendas(fazendas=[Fazenda(**f) for f in fems.listar()])


@operacao("leitura")
def ler_fazenda(entrada: EntradaIdFazenda) -> Fazenda:
    """Cadastro de uma fazenda e as cargas que o FEMS instancia para ela."""
    return Fazenda(**fems.fazenda(entrada.id))


@operacao("escrita")
def criar_fazenda(entrada: EntradaFazenda) -> Fazenda:
    """Cria uma fazenda (id FAZ-NNN) em configs/fazendas/; vira fonte de dados `fems` com esse id.

    Overrides trocam quantidade e/ou potência de equipamentos do catálogo.
    """
    return Fazenda(**fems.criar(entrada))


@operacao("escrita")
def apagar_fazenda(entrada: EntradaIdFazenda) -> Ok:
    """Apaga uma fazenda criada no dashboard. As de referência não podem ser apagadas."""
    fems.apagar(entrada.id)
    return Ok(mensagem=f"Fazenda {entrada.id} apagada.")


@operacao("leitura")
def simular_fazenda(entrada: EntradaIdFazenda) -> SimulacaoFazenda:
    """Simula o ano da fazenda no FEMS: resumo mensal (consumo, geração, custo) e ranking de equipamentos."""
    return SimulacaoFazenda(**fems.resumo(entrada.id))


@operacao("leitura")
def serie_fazenda(entrada: EntradaSerieFazenda) -> SerieFazenda:
    """Fatura hora a hora de um mês da fazenda no FEMS (consumo, geração, tarifa, custo)."""
    return SerieFazenda(horas=fems.serie(entrada.id, entrada.mes))


@operacao("escrita")
def gerar_dataset(entrada: EntradaDataset) -> Dataset:
    """Gera o dataset Parquet da fazenda em outputs/datasets/ (para a fonte `fems-parquet`).

    Para treinar não é preciso: a fonte `fems` gera os dados na hora com o id da fazenda.
    """
    return Dataset(**fems.gerar_dataset(entrada.id, entrada.ano, entrada.seed))


@operacao("leitura")
def esperar_job(entrada: EntradaEsperarJob) -> Job:
    """Espera um job terminar (ou o tempo acabar) e devolve o estado. Útil para agentes de IA."""
    limite = time.monotonic() + entrada.timeout_s
    job = fila.ler(entrada.job_id)
    while job.estado in ("na_fila", "rodando") and time.monotonic() < limite:
        time.sleep(2)
        job = fila.ler(entrada.job_id)
    return job


# ── Propostas (D7) ───────────────────────────────────────────────

propostas = Propostas()


@operacao("escrita")
def criar_proposta(entrada: EntradaProposta) -> Proposta:
    """Registra uma proposta de mudança (config ou diff de código) para uma pessoa aprovar.

    Nada é aplicado agora. Config: `valores` sobre `config_base`, gravada como `config_nome`.
    Código: diff unificado contra o repositório (checado com `git apply --check`).
    """
    return propostas.criar(entrada, origem=llm.SESSAO_ATUAL.get())


@operacao("leitura")
def listar_propostas() -> ListaPropostas:
    """Propostas, da mais nova à mais antiga, com o estado (pendente, aprovada, rejeitada)."""
    return ListaPropostas(propostas=propostas.listar())


@operacao("aprovacao")
def aprovar_proposta(entrada: EntradaIdProposta) -> Proposta:
    """Aprova: config vira configs/<nome>.toml; código vira o branch local proposta/<id>.

    Só pela tela (não é ferramenta MCP nem da LLM).
    """
    return propostas.aprovar(entrada.id)


@operacao("aprovacao")
def rejeitar_proposta(entrada: EntradaRejeitar) -> Proposta:
    """Rejeita uma proposta pendente, com o motivo. Só pela tela."""
    return propostas.rejeitar(entrada.id, entrada.motivo)


# ── LLM (chat e revisora) ────────────────────────────────────────

_OPS_DA_LLM = {"criar_proposta"}
_FORA_DA_LLM = {
    "opcoes_llm",
    "listar_sessoes_llm",
    "iniciar_llm",
    "enviar_llm",
    "ler_llm",
    "parar_llm",
}


def _permitida_para_llm(op: Operacao) -> bool:
    """Leitura e jobs, mais criar_proposta. Nada que grave config, código ou apague."""
    if op.nome in _FORA_DA_LLM:
        return False
    return op.efeito in ("leitura", "job") or op.nome in _OPS_DA_LLM


sessoes_llm = SessoesLLM(REGISTRO, _permitida_para_llm)


@operacao("leitura")
def opcoes_llm() -> OpcoesLLM:
    """Provedores de LLM (configurados ou não no .env) e o objetivo padrão da revisora."""
    return OpcoesLLM(
        provedores=[ProvedorLLM(**p) for p in llm.provedores()],
        objetivo_revisora=llm.OBJETIVO_REVISORA,
    )


@operacao("leitura")
def listar_sessoes_llm() -> ListaSessoesLLM:
    """Sessões de LLM (chat e revisora), da mais nova à mais antiga."""
    return ListaSessoesLLM(sessoes=sessoes_llm.listar())


@operacao("escrita")
def iniciar_llm(entrada: EntradaIniciarLLM) -> SessaoLLM:
    """Abre uma sessão de LLM (chat ou revisora) e envia a primeira mensagem; responde em segundo plano."""
    return sessoes_llm.iniciar(entrada.provedor, entrada.modelo, entrada.modo, entrada.mensagem)


@operacao("escrita")
def enviar_llm(entrada: EntradaMensagemLLM) -> SessaoLLM:
    """Manda mais uma mensagem numa sessão que já respondeu."""
    return sessoes_llm.enviar(entrada.id, entrada.mensagem)


@operacao("leitura")
def ler_llm(entrada: EntradaLerLLM) -> TrechoLLM:
    """Eventos da sessão a partir de `desde` (mensagens, chamadas de ferramenta e resultados)."""
    sessao, eventos = sessoes_llm.eventos(entrada.id, entrada.desde)
    return TrechoLLM(sessao=sessao, eventos=eventos, proximo=entrada.desde + len(eventos))


@operacao("escrita")
def parar_llm(entrada: EntradaIdLLM) -> SessaoLLM:
    """Pede para a sessão parar depois da chamada em andamento."""
    return sessoes_llm.parar(entrada.id)
