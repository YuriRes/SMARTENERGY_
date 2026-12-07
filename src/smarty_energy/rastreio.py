"""Rastreabilidade de execuções: de onde veio, com o quê e em que estado do código.

Cada execução que produz resultado (treino, avaliação, protocolo) grava o dicionário
devolvido por :func:`coletar_rastreio` junto das saídas. Regra 3 da ADR-0001: um
resultado sem config, dados, seed e commit não existe, e execução com código não
commitado ("suja") não pode ir para artigo.
"""

from __future__ import annotations

import hashlib
import platform
import secrets
import subprocess
from datetime import datetime
from importlib import metadata
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]

# Pacotes cujas versões influenciam os números.
PACOTES = ("numpy", "pandas", "pydantic", "mcp", "openai", "anthropic")


def nova_seed() -> int:
    """Sorteia uma seed (32 bits) para quando o usuário não informa uma."""
    return secrets.randbelow(2**32)


def _git(*args: str) -> str | None:
    try:
        r = subprocess.run(
            ["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True, timeout=10
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip()


def estado_git() -> dict:
    """Commit atual e se há mudanças não commitadas em arquivos versionados.

    Returns
    -------
    dict
        ``commit`` (hash ou None fora de um repositório git), ``branch`` e
        ``sujo`` (True se há alterações não commitadas; None se não foi possível saber).
    """
    commit = _git("rev-parse", "HEAD")
    status = _git("status", "--porcelain", "--untracked-files=no")
    return {
        "commit": commit,
        "branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
        "sujo": None if status is None else bool(status),
    }


def versoes() -> dict:
    """Versões do Python e dos pacotes que afetam os resultados."""
    v = {"python": platform.python_version()}
    for p in PACOTES:
        try:
            v[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            v[p] = None
    return v


def hash_dados(dias: list[pd.DataFrame], tarifa_24h: np.ndarray) -> str:
    """SHA-256 do conteúdo da base (dias na ordem dada + tarifa).

    Muda se qualquer valor, coluna ou a ordem dos dias mudar; não depende de
    caminho de arquivo nem de data de modificação.
    """
    h = hashlib.sha256()
    for dia in dias:
        h.update(",".join(map(str, dia.columns)).encode())
        h.update(pd.util.hash_pandas_object(dia, index=True).to_numpy().tobytes())
    h.update(np.asarray(tarifa_24h, dtype=float).tobytes())
    return h.hexdigest()


def coletar_rastreio(
    dias: list[pd.DataFrame] | None = None,
    tarifa_24h: np.ndarray | None = None,
    *,
    seed: int | None = None,
    fonte_dados: str | None = None,
) -> dict:
    """Reúne o rastro de uma execução.

    Parameters
    ----------
    dias, tarifa_24h
        Base usada (para o hash). Se omitidos, o hash fica None.
    seed
        Seed usada em ``np.random.seed``.
    fonte_dados
        Rótulo legível da base (ex.: ``"FEMS (dados/fems_faz_002)"``).

    Returns
    -------
    dict
        ``registrado_em``, ``seed``, ``fonte_dados``, ``hash_dados``, ``n_dias``,
        ``git`` (commit, branch, sujo) e ``versoes``.
    """
    return {
        "registrado_em": datetime.now().isoformat(timespec="seconds"),
        "seed": seed,
        "fonte_dados": fonte_dados,
        "hash_dados": hash_dados(dias, tarifa_24h) if dias is not None else None,
        "n_dias": len(dias) if dias is not None else None,
        "git": estado_git(),
        "versoes": versoes(),
    }
