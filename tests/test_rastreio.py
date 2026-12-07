"""Rastreabilidade de execuções (etapa 3, regra 3 da ADR-0001)."""

import pandas as pd

import smarty_energy.runs as runs
from smarty_energy.agents import construir_agentes
from smarty_energy.rastreio import coletar_rastreio, estado_git, hash_dados


def _base():
    dias = [pd.DataFrame({"hora": range(24), "solar_kw": [float(h) for h in range(24)]})]
    return dias, [0.68] * 18 + [1.10] * 3 + [0.68] * 3


def test_hash_dados_e_estavel_e_sensivel_a_qualquer_valor():
    dias, tarifa = _base()
    h1 = hash_dados(dias, tarifa)
    assert h1 == hash_dados([d.copy() for d in dias], list(tarifa))
    alterado = [dias[0].copy()]
    alterado[0].loc[5, "solar_kw"] += 1e-9
    assert hash_dados(alterado, tarifa) != h1
    assert hash_dados(dias, tarifa[:-1] + [0.69]) != h1


def test_estado_git_no_repositorio():
    g = estado_git()
    assert g["commit"] is None or len(g["commit"]) == 40
    assert g["sujo"] in (True, False, None)


def test_salvar_run_grava_rastreio_e_metricas_por_episodio(tmp_path, monkeypatch):
    monkeypatch.setattr(runs, "RUNS_DIR", tmp_path / "runs")
    monkeypatch.setattr(runs, "_LATEST", tmp_path / "runs" / "latest.txt")
    dias, tarifa = _base()
    rastro = coletar_rastreio(dias, tarifa, seed=123, fonte_dados="teste")
    hist = {
        "n_episodios": 3,
        "config_completo": {},
        "rewards": [-1.0, -0.5, -0.2],
        "custos": [10.0, 9.0, 8.5],
        "epsilons": [1.0, 0.9, 0.8],
    }

    run_id = runs.salvar_run(construir_agentes(), hist, run_id="r1", rastreio=rastro)

    meta = runs.ler_meta(run_id)
    assert meta["rastreio"]["seed"] == 123
    assert meta["rastreio"]["hash_dados"] == hash_dados(dias, tarifa)
    assert set(meta["rastreio"]["git"]) == {"commit", "branch", "sujo"}
    csv = pd.read_csv(runs.caminho_run(run_id) / "metricas_episodios.csv")
    assert list(csv.columns) == ["episodio", "rewards", "custos", "epsilons"]
    assert csv["custos"].tolist() == [10.0, 9.0, 8.5]
