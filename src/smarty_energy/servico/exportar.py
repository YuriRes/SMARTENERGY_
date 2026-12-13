"""Figuras e tabelas de um run prontas para artigo (gravadas em ``<run>/exportado/``).

Tudo é gerado por código a partir dos arquivos do run (regra de apoio a artigos da
ADR-0001): ``metricas_episodios.csv``, ``avaliacao.json`` e ``trace_avaliacao.csv.gz``.
Junto vai ``origem.json`` (run, seed, commit, config e período), para que a figura
nunca fique sem a sua procedência.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from .analise import ARQUIVO_TRACE  # noqa: E402

PASTA = "exportado"
NOMES = {"sem_agente": "Sem agente", "heuristico": "Heurístico", "rl": "RL (IQL)"}
CORES = {"sem_agente": "#7f8c8d", "heuristico": "#c0392b", "rl": "#1f6f8b"}


def _ler_json(arq: Path) -> dict | None:
    return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else None


def _salvar(fig, destino: Path, nome: str) -> list[str]:
    fig.tight_layout()
    arquivos = []
    for ext in ("png", "pdf"):
        fig.savefig(destino / f"{nome}.{ext}", dpi=200)
        arquivos.append(f"{nome}.{ext}")
    plt.close(fig)
    return arquivos


def _curva(pasta: Path) -> pd.DataFrame | None:
    for nome in ("metricas_episodios.csv", "metricas_episodios.csv.gz"):
        if (pasta / nome).exists():
            return pd.read_csv(pasta / nome)
    return None


def exportar(pasta: Path) -> list[str]:
    """Gera as figuras e tabelas possíveis com o que o run tem. Devolve os nomes gerados."""
    destino = pasta / PASTA
    destino.mkdir(exist_ok=True)
    meta = _ler_json(pasta / "meta.json") or {}
    aval = _ler_json(pasta / "avaliacao.json")
    rastro = meta.get("rastreio") or {}
    gerados: list[str] = []

    # Procedência
    origem = {
        "run_id": pasta.name,
        "seed": rastro.get("seed"),
        "commit": (rastro.get("git") or {}).get("commit"),
        "sujo": (rastro.get("git") or {}).get("sujo"),
        "citavel": rastro.get("citavel"),
        "arquivo_config": rastro.get("arquivo_config"),
        "fonte_dados": meta.get("fonte_dados"),
        "periodo_avaliado": (aval or {}).get("periodo"),
        "divisao": (aval or {}).get("divisao"),
        "config_completo": meta.get("config_completo"),
    }
    (destino / "origem.json").write_text(
        json.dumps(origem, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    gerados.append("origem.json")

    # Curva de aprendizado (média móvel de 1 % dos episódios)
    df = _curva(pasta)
    if df is not None and "custos" in df:
        janela = max(1, len(df) // 100)
        fig, ax = plt.subplots(figsize=(6.4, 3.6))
        ax.plot(df["episodio"], df["custos"], color="#1f6f8b", alpha=0.25, lw=0.6, label="episódio")
        ax.plot(
            df["episodio"],
            df["custos"].rolling(janela, min_periods=1).mean(),
            color="#1f6f8b",
            lw=1.6,
            label=f"média móvel ({janela} ep.)",
        )
        ax.set_xlabel("Episódio")
        ax.set_ylabel("Custo do episódio (R$)")
        ax.legend(frameon=False)
        ax.grid(alpha=0.3)
        gerados += _salvar(fig, destino, "curva_aprendizado")

    # Tabela por controlador
    if aval and aval.get("controladores"):
        linhas = []
        for chave, c in aval["controladores"].items():
            linhas.append(
                {
                    "Controlador": NOMES.get(chave, chave),
                    "Custo (R$/dia)": round(c["custo_r_dia"], 2),
                    "Rede (kWh/dia)": round(c["rede_kwh_dia"], 2),
                    "Violações SoC/dia": round(c["violacoes_soc_dia"], 2),
                    "Reward/dia": round(c["reward_dia"], 1),
                }
            )
        tabela = pd.DataFrame(linhas)
        tabela.to_csv(destino / "tabela_controladores.csv", index=False)
        tex = tabela.to_latex(index=False, float_format="%.2f", escape=True)
        (destino / "tabela_controladores.tex").write_text(
            f"% Run {pasta.name}, período {aval.get('periodo')}\n{tex}", encoding="utf-8"
        )
        gerados += ["tabela_controladores.csv", "tabela_controladores.tex"]

    # Custo diário por controlador
    if (pasta / ARQUIVO_TRACE).exists():
        trace = pd.read_csv(pasta / ARQUIVO_TRACE)
        diario = trace.groupby(["data", "controlador"])["custo_r"].sum().unstack("controlador")
        fig, ax = plt.subplots(figsize=(6.4, 3.6))
        for chave in diario.columns:
            ax.plot(
                pd.to_datetime(diario.index),
                diario[chave],
                color=CORES.get(chave),
                lw=1.4,
                label=NOMES.get(chave, chave),
            )
        ax.set_ylabel("Custo diário (R$)")
        ax.legend(frameon=False)
        ax.grid(alpha=0.3)
        fig.autofmt_xdate()
        gerados += _salvar(fig, destino, "custo_diario")
        diario.round(2).to_csv(destino / "custo_diario.csv")
        gerados.append("custo_diario.csv")

    return gerados
