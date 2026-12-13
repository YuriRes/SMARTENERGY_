"""Análises de um run a partir do trace da avaliação (``trace_avaliacao.csv.gz``).

Nada é re-simulado: tudo sai do que o ``main.py`` gravou ao avaliar o run. Runs
antigos, sem trace, precisam ser avaliados de novo (job "avaliacao").
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .erros import EntradaInvalida, NaoEncontrado

ARQUIVO_TRACE = "trace_avaliacao.csv.gz"

# Máquina → (colunas de demanda nominal, colunas de consumo realizado)
MAQUINAS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "Pivô (irrigação)": (("pivo_kw_nominal",), ("pivo_kw_consumido",)),
    "Bomba de captação": (("captacao_kw_nominal",), ("captacao_kw_consumido",)),
    "Sede / escritório": (("sede_kw_nominal",), ("sede_kw_consumido",)),
    "Secador e silo": (
        ("silo_kw_nominal", "secador_kw_nominal"),
        ("silo_kw_consumido", "secador_kw_consumido"),
    ),
}

# Colunas devolvidas na exploração de um dia
COLUNAS_DIA = (
    "hora",
    "soc",
    "geracao_kw",
    "solar_kw",
    "eolico_kw",
    "consumo_kw",
    "importacao",
    "exportacao",
    "custo_r",
    "tarifa",
    "bat_carga",
    "bat_descarga",
    "fonte_geracao_kwh",
    "fonte_bateria_kwh",
    "fonte_rede_kwh",
    "kwh_cortado",
    "a_arm",
    "a_cons",
    "a_ger",
)


def ler_trace(pasta: Path) -> pd.DataFrame:
    arq = pasta / ARQUIVO_TRACE
    if not arq.exists():
        raise NaoEncontrado(
            "Este run não tem o trace da avaliação. Avalie de novo (job 'avaliacao') para gerá-lo."
        )
    return pd.read_csv(arq)


def resumo_dias(trace: pd.DataFrame) -> list[dict]:
    """Um item por dia: data e custo diário de cada controlador."""
    custos = trace.groupby(["dia", "data", "controlador"])["custo_r"].sum().unstack("controlador")
    return [
        {"dia": int(dia), "data": str(data), "custos": {k: float(v) for k, v in linha.items()}}
        for (dia, data), linha in custos.iterrows()
    ]


def dia(trace: pd.DataFrame, indice: int) -> dict:
    """Hora a hora de cada controlador num dia, mais a demanda nominal do dia."""
    sel = trace[trace["dia"] == indice]
    if sel.empty:
        raise EntradaInvalida(f"Dia {indice} fora da avaliação deste run.")
    por_controlador = {
        nome: grupo.sort_values("hora")[list(COLUNAS_DIA)].astype(float).to_dict("list")
        for nome, grupo in sel.groupby("controlador")
    }
    nominal_cols = [c for c in sel.columns if c.endswith("_nominal")]
    base = sel[sel["controlador"] == sel["controlador"].iloc[0]].sort_values("hora")
    return {
        "dia": indice,
        "data": str(sel["data"].iloc[0]),
        "controladores": por_controlador,
        "demanda_nominal": base[nominal_cols].fillna(0.0).sum(axis=1).astype(float).tolist(),
    }


def maquina(trace: pd.DataFrame, nome: str) -> dict:
    """Demanda nominal (dia × hora), perfil horário médio e consumo diário por controlador."""
    if nome not in MAQUINAS:
        raise EntradaInvalida(f"Máquina desconhecida: {nome}. Opções: {', '.join(MAQUINAS)}")
    cols_nom, cols_cons = MAQUINAS[nome]
    t = trace.copy()
    t["_nominal"] = t[[c for c in cols_nom if c in t]].fillna(0.0).sum(axis=1)
    t["_consumo"] = t[[c for c in cols_cons if c in t]].fillna(0.0).sum(axis=1)
    primeiro = t["controlador"].iloc[0]
    base = t[t["controlador"] == primeiro]
    matriz = base.pivot_table(index="dia", columns="hora", values="_nominal", aggfunc="sum")
    datas = base.groupby("dia")["data"].first().reindex(matriz.index)
    perfil = t.groupby(["controlador", "hora"])["_consumo"].mean().unstack("controlador")
    diario = t.groupby(["controlador", "dia"])["_consumo"].sum().unstack("controlador")
    return {
        "maquina": nome,
        "datas": [str(d) for d in datas],
        "demanda_nominal": matriz.fillna(0.0).astype(float).values.tolist(),
        "perfil_demanda": base.groupby("hora")["_nominal"].mean().astype(float).tolist(),
        "perfil_consumo": {k: perfil[k].astype(float).tolist() for k in perfil.columns},
        "consumo_diario": {k: diario[k].astype(float).tolist() for k in diario.columns},
    }
