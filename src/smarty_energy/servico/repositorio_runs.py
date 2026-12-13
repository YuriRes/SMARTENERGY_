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
from pathlib import Path

import pandas as pd

from .. import runs
from ..config import _ROOT
from .erros import EntradaInvalida, NaoEncontrado
from .modelos import CurvaDeAprendizado, DetalheRun, ResumoControlador, ResumoRun

DIR_ARQUIVADOS = _ROOT / "resultados" / "runs"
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
        return sorted(vistos.values(), key=lambda r: r.run_id, reverse=True)

    # ── leitura ───────────────────────────────────────────────────

    def ler(self, run_id: str) -> DetalheRun:
        origem, pasta = self._localizar(run_id)
        return DetalheRun(
            resumo=_resumo(pasta, origem),
            meta=_ler_json(pasta / "meta.json") or {},
            avaliacao=_ler_json(pasta / "avaliacao.json"),
            curva=_curva(pasta, origem),
            arquivos=sorted(p.name for p in pasta.iterdir() if p.is_file()),
        )

    # ── edição (só local) ─────────────────────────────────────────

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


def _curva(pasta: Path, origem: str) -> CurvaDeAprendizado | None:
    """Curva por episódio, reduzida a ~600 pontos (média de cada bloco de episódios)."""
    csv = pasta / "metricas_episodios.csv"
    if csv.exists():
        df = pd.read_csv(csv)
    elif origem == "local" and (pasta / "training_history.pkl").exists():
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
        df = pd.DataFrame(
            {"episodio": range(1, n + 1), **{k: list(v)[:n] for k, v in series.items()}}
        )
    else:
        return None
    if df.empty:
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
