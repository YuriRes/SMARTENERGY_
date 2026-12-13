"""Registro de operações: a "porta única" do plano da etapa 10 (D4).

Cada operação é uma função tipada (entrada e saída em Pydantic), com docstring em
português e uma marca de efeito (``leitura``, ``escrita`` ou ``job``). Os adaptadores
HTTP (``api/app.py``) e MCP são gerados a partir de ``REGISTRO``: uma operação nova
aparece nos dois sem código extra.
"""

from __future__ import annotations

import inspect
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel

from ..dados import FONTES
from ..divisoes import DIVISOES
from . import analise, exportar
from .jobs import FilaDeJobs, listar_configs
from .modelos import (
    ArquivosGerados,
    DetalheRun,
    DiaRun,
    DiasRun,
    EntradaAtualizarRun,
    EntradaCriarJob,
    EntradaDia,
    EntradaJob,
    EntradaLogJob,
    EntradaMaquina,
    EntradaRun,
    Job,
    ListaJobs,
    ListaRuns,
    MaquinaRun,
    Ok,
    OpcoesExperimento,
    ResumoRun,
    TrechoLog,
)
from .repositorio_runs import RepositorioDeRuns

Efeito = Literal["leitura", "escrita", "job"]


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
        configs=listar_configs(), fontes=sorted(FONTES), divisoes=sorted(DIVISOES)
    )


@operacao("job")
def criar_job(entrada: EntradaCriarJob) -> Job:
    """Põe um job na fila: treino (main.py), avaliação de um run (main.py --run) ou testes (pytest).

    Um job roda por vez; os demais esperam na fila.
    """
    return fila.criar(entrada.tipo, entrada.parametros)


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
