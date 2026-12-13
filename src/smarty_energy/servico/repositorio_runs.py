"""Leitura de runs num ponto só (``RepositorioDeRuns``, plano da etapa 10, §4).

Duas fontes:

- **local**: ``outputs/runs/<run_id>/`` (fora do git), onde o ``main.py`` grava cada treino;
- **arquivado**: ``resultados/runs/<run_id>/`` (versionado), só com as partes leves
  (``meta.json``, ``avaliacao.json``, ``metricas_episodios.csv``).

Cada run listado diz de onde veio. Uma fonte nova no futuro entra só neste módulo.
Só os runs locais podem ser editados (rótulo, favorito).
"""

from __future__ import annotations

import json
import pickle
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

from .. import runs
from ..config import _ROOT
from .erros import EntradaInvalida, NaoEncontrado
from .modelos import CurvaDeAprendizado, DetalheRun, ResumoControlador, ResumoRun

DIR_ARQUIVADOS = _ROOT / "resultados" / "runs"
LIMITE_ARQUIVO = 1_000_000  # bytes por arquivo em resultados/ (plano §4.1)
_PONTOS_ARQUIVO = 5000  # a curva arquivada é reduzida a no máximo isso
_RUN_ID = re.compile(r"^[A-Za-z0-9_.\-]{1,80}$")
_PONTOS_CURVA = 600


class RepositorioDeRuns:
    """Lista, lê e edita runs das pastas local e arquivada."""

    def __init__(self, dir_local: Path | None = None, dir_arquivado: Path | None = None):
        self.dir_local = dir_local or runs.RUNS_DIR
        self.dir_arquivado = dir_arquivado or DIR_ARQUIVADOS

    # ── descoberta ────────────────────────────────────────────────

    def _fontes(self) -> list[tuple[str, Path]]:
        return [("local", self.dir_local), ("arquivado", self.dir_arquivado)]

    def _localizar(self, run_id: str) -> tuple[str, Path]:
        if not _RUN_ID.match(run_id or ""):
            raise EntradaInvalida(f"run_id inválido: {run_id!r}")
        for origem, base in self._fontes():
            pasta = base / run_id
            if pasta.is_dir() and _eh_run(pasta):
                return origem, pasta
        raise NaoEncontrado(f"Run '{run_id}' não encontrado")

    def listar(self) -> list[ResumoRun]:
        """Runs das duas fontes, do mais recente para o mais antigo (o local ganha em empate)."""
        vistos: dict[str, ResumoRun] = {}
        for origem, base in self._fontes():
            if not base.is_dir():
                continue
            for pasta in base.iterdir():
                if pasta.is_dir() and _eh_run(pasta) and pasta.name not in vistos:
                    vistos[pasta.name] = _resumo(pasta, origem)
                    vistos[pasta.name].arquivado = (self.dir_arquivado / pasta.name).is_dir()
        return sorted(vistos.values(), key=lambda r: r.run_id, reverse=True)

    # ── leitura ───────────────────────────────────────────────────

    def ler(self, run_id: str) -> DetalheRun:
        origem, pasta = self._localizar(run_id)
        resumo = _resumo(pasta, origem)
        resumo.arquivado = (self.dir_arquivado / run_id).is_dir()
        return DetalheRun(
            resumo=resumo,
            meta=_ler_json(pasta / "meta.json") or {},
            avaliacao=_ler_json(pasta / "avaliacao.json"),
            curva=_curva(pasta, origem),
            arquivos=sorted(p.name for p in pasta.iterdir() if p.is_file()),
        )

    def pasta(self, run_id: str) -> tuple[str, Path]:
        """Origem e pasta do run (para quem precisa ler arquivos dele)."""
        return self._localizar(run_id)

    # ── edição (só local) ─────────────────────────────────────────

    def arquivar(self, run_id: str) -> list[str]:
        """Copia as partes leves de um run local para ``resultados/runs/<run_id>/`` (git).

        Entram meta, avaliação, trace da avaliação, curva por episódio (reduzida a no máximo
        5.000 pontos) e Q-tables em ``.npz`` (sem pickle). Ficam de fora o histórico em
        pickle, logs e figuras. Nenhum arquivo pode passar de 1 MB.
        """
        origem, pasta = self._localizar(run_id)
        if origem != "local":
            raise EntradaInvalida("Este run já está arquivado.")
        destino = self.dir_arquivado / run_id
        destino.mkdir(parents=True, exist_ok=True)
        gerados = []
        for nome in ("meta.json", "avaliacao.json", "trace_avaliacao.csv.gz"):
            if (pasta / nome).exists():
                shutil.copy2(pasta / nome, destino / nome)
                gerados.append(nome)
        df = _ler_curva_df(pasta, origem)
        if df is not None:
            bloco = max(1, -(-len(df) // _PONTOS_ARQUIVO))
            if bloco > 1:
                df = df.groupby(df.index // bloco).mean(numeric_only=True)
                df["episodio"] = df["episodio"].round().astype(int)
            df.to_csv(destino / "metricas_episodios.csv.gz", index=False, float_format="%.6g")
            gerados.append("metricas_episodios.csv.gz")
        for qtable in sorted(pasta.glob("qtable_*.pkl")):
            nome = qtable.with_suffix(".npz").name
            _qtable_para_npz(qtable, destino / nome)
            gerados.append(nome)
        grandes = [n for n in gerados if (destino / n).stat().st_size > LIMITE_ARQUIVO]
        if grandes:
            shutil.rmtree(destino)
            raise EntradaInvalida(f"Arquivos acima de 1 MB, nada foi arquivado: {grandes}")
        return gerados

    def apagar(self, run_id: str) -> None:
        """Apaga um run local (outputs/runs). Runs arquivados só saem pelo git."""
        origem, pasta = self._localizar(run_id)
        if origem != "local":
            raise EntradaInvalida("Runs arquivados no git não são apagados pelo dashboard.")
        if pasta.parent == runs.RUNS_DIR:
            runs.deletar_run(run_id)  # também reaponta o latest.txt
        else:
            shutil.rmtree(pasta)

    def atualizar(
        self, run_id: str, rotulo: str | None = None, favorito: bool | None = None
    ) -> ResumoRun:
        origem, pasta = self._localizar(run_id)
        if origem != "local":
            raise EntradaInvalida("Runs arquivados no git não são editados pelo dashboard.")
        meta = _ler_json(pasta / "meta.json") or {"run_id": run_id}
        if rotulo is not None:
            meta["label"] = rotulo.strip()
        if favorito is not None:
            meta["favorito"] = bool(favorito)
        (pasta / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return _resumo(pasta, origem)


# ──────────────────────────────────────────────────────────────
# Internos
# ──────────────────────────────────────────────────────────────


def _eh_run(pasta: Path) -> bool:
    return (pasta / "meta.json").exists() or (pasta / "training_history.pkl").exists()


def _ler_json(arquivo: Path) -> dict | None:
    if not arquivo.exists():
        return None
    try:
        return json.loads(arquivo.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def _num(valor) -> float | None:
    try:
        return None if valor is None else float(valor)
    except (TypeError, ValueError):
        return None


def _resumo(pasta: Path, origem: str) -> ResumoRun:
    meta = _ler_json(pasta / "meta.json") or {}
    aval = _ler_json(pasta / "avaliacao.json")
    rastro = meta.get("rastreio") or {}
    git = rastro.get("git") or {}
    controladores = {}
    if aval:
        for nome, valores in (aval.get("controladores") or {}).items():
            controladores[nome] = ResumoControlador(**valores)
    return ResumoRun(
        run_id=pasta.name,
        origem=origem,
        criado_em=meta.get("criado_em"),
        rotulo=meta.get("label") or "",
        favorito=bool(meta.get("favorito", False)),
        n_episodios=meta.get("n_episodios"),
        duracao_s=_num(meta.get("duracao_s")),
        custo_final=_num(meta.get("custo_final")),
        melhor_custo_medio=_num(meta.get("best_custo_med")),
        fonte_dados=meta.get("fonte_dados"),
        seed=rastro.get("seed"),
        commit=git.get("commit"),
        sujo=git.get("sujo"),
        citavel=rastro.get("citavel"),
        avaliacao=controladores or None,
        periodo_avaliado=(aval or {}).get("periodo"),
    )


def _qtable_para_npz(origem: Path, destino: Path) -> None:
    with open(origem, "rb") as f:
        dados = pickle.load(f)
    q = dados.get("q_table", {})
    chaves = np.array(list(q.keys()), dtype=np.int16)
    valores = np.array([np.asarray(v, dtype=np.float32) for v in q.values()], dtype=np.float32)
    np.savez_compressed(
        destino,
        estados=chaves,
        valores=valores,
        epsilon=np.float32(dados.get("epsilon") or 0.0),
        n_updates=np.int64(dados.get("n_updates") or 0),
        n_acoes=np.int16(dados.get("n_acoes") or (valores.shape[1] if valores.ndim == 2 else 0)),
    )


def _ler_curva_df(pasta: Path, origem: str) -> pd.DataFrame | None:
    for nome in ("metricas_episodios.csv", "metricas_episodios.csv.gz"):
        if (pasta / nome).exists():
            return pd.read_csv(pasta / nome)
    if origem == "local" and (pasta / "training_history.pkl").exists():
        # Runs locais antigos não têm o CSV; o pickle é do próprio usuário (nunca de terceiros).
        try:
            with open(pasta / "training_history.pkl", "rb") as f:
                hist = pickle.load(f)
        except (pickle.PickleError, EOFError, OSError, AttributeError, ModuleNotFoundError):
            return None
        series = {k: hist.get(k) for k in ("rewards", "custos", "epsilons") if hist.get(k)}
        if not series:
            return None
        n = min(len(v) for v in series.values())
        return pd.DataFrame(
            {"episodio": range(1, n + 1), **{k: list(v)[:n] for k, v in series.items()}}
        )
    return None


def _curva(pasta: Path, origem: str) -> CurvaDeAprendizado | None:
    """Curva por episódio, reduzida a ~600 pontos (média de cada bloco de episódios)."""
    df = _ler_curva_df(pasta, origem)
    if df is None or df.empty:
        return None
    bloco = max(1, -(-len(df) // _PONTOS_CURVA))
    grupos = df.groupby((df.index // bloco), sort=True).mean(numeric_only=True)

    def coluna(nome: str) -> list[float] | None:
        return [float(v) for v in grupos[nome]] if nome in grupos else None

    return CurvaDeAprendizado(
        episodio=[int(round(v)) for v in grupos["episodio"]],
        reward=coluna("rewards"),
        custo=coluna("custos"),
        epsilon=coluna("epsilons"),
        episodios_por_ponto=bloco,
        n_episodios=len(df),
    )
