"""Camada de serviço do dashboard (etapa 10, fase 10.1): runs, fila de jobs e API."""

import json
import sys
import time

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from smarty_energy.api.app import criar_app
from smarty_energy.servico import jobs as mod_jobs
from smarty_energy.servico import operacoes
from smarty_energy.servico.erros import EntradaInvalida, NaoEncontrado
from smarty_energy.servico.jobs import FilaDeJobs, montar_comando
from smarty_energy.servico.modelos import ParametrosJob
from smarty_energy.servico.repositorio_runs import RepositorioDeRuns


def _criar_run(base, run_id, *, avaliacao=True, n=50):
    pasta = base / run_id
    pasta.mkdir(parents=True)
    (pasta / "meta.json").write_text(
        json.dumps(
            {
                "run_id": run_id,
                "criado_em": "2026-12-13T10:00:00",
                "n_episodios": n,
                "label": "",
                "favorito": False,
                "rastreio": {"seed": 7, "citavel": False, "git": {"commit": "abc", "sujo": True}},
            }
        ),
        encoding="utf-8",
    )
    pd.DataFrame(
        {
            "episodio": range(1, n + 1),
            "rewards": [-float(i) for i in range(n)],
            "custos": [100.0 - i for i in range(n)],
            "epsilons": [1.0] * n,
        }
    ).to_csv(pasta / "metricas_episodios.csv", index=False)
    if avaliacao:
        ctrl = {
            "custo_r_dia": 90.0,
            "rede_kwh_dia": 1.0,
            "violacoes_soc_dia": 0.0,
            "reward_dia": -1.0,
        }
        (pasta / "avaliacao.json").write_text(
            json.dumps({"periodo": "jan", "controladores": {"rl": ctrl, "heuristico": ctrl}}),
            encoding="utf-8",
        )
    return pasta


@pytest.fixture
def repo(tmp_path):
    local, arquivado = tmp_path / "local", tmp_path / "arquivado"
    _criar_run(local, "2026-12-13_100000")
    _criar_run(arquivado, "2026-01-01_000000", avaliacao=False, n=2000)
    return RepositorioDeRuns(local, arquivado)


# ── RepositorioDeRuns ─────────────────────────────────────────


def test_lista_as_duas_fontes_e_diz_a_origem(repo):
    runs = repo.listar()
    assert [(r.run_id, r.origem) for r in runs] == [
        ("2026-12-13_100000", "local"),
        ("2026-01-01_000000", "arquivado"),
    ]
    assert runs[0].avaliacao["rl"].custo_r_dia == 90.0
    assert runs[0].seed == 7 and runs[0].sujo is True
    assert runs[1].avaliacao is None


def test_curva_reduzida_preserva_a_media(repo):
    curva = repo.ler("2026-01-01_000000").curva
    assert curva.n_episodios == 2000
    assert len(curva.episodio) <= 600
    assert sum(curva.custo) / len(curva.custo) == pytest.approx(100.0 - 999.5, abs=1.0)


def test_atualizar_so_runs_locais(repo):
    r = repo.atualizar("2026-12-13_100000", rotulo=" teste ", favorito=True)
    assert (r.rotulo, r.favorito) == ("teste", True)
    with pytest.raises(EntradaInvalida):
        repo.atualizar("2026-01-01_000000", rotulo="x")


def test_run_id_invalido_ou_inexistente(repo):
    with pytest.raises(EntradaInvalida):
        repo.ler("../fora")
    with pytest.raises(NaoEncontrado):
        repo.ler("nao_existe")


# ── Fila de jobs ──────────────────────────────────────────────


def test_comando_valida_o_que_vem_da_tela():
    cmd = montar_comando("treino", ParametrosJob(config="rapido.toml", seed=3))
    assert cmd[1:] == [
        "main.py",
        "--sem-dashboard",
        "--config",
        "configs/rapido.toml",
        "--seed",
        "3",
    ]
    with pytest.raises(EntradaInvalida):
        montar_comando("treino", ParametrosJob(config="../segredo.toml"))
    with pytest.raises(EntradaInvalida):
        montar_comando("treino", ParametrosJob(fonte="inexistente"))
    with pytest.raises(EntradaInvalida):
        montar_comando("avaliacao", ParametrosJob())


def _esperar(fila, job_id, estados, limite=30):
    fim = time.time() + limite
    while time.time() < fim:
        fila.passo()
        job = fila.ler(job_id)
        if job.estado in estados:
            return job
        time.sleep(0.2)
    raise AssertionError(f"job {job_id} ficou em {fila.ler(job_id).estado}")


@pytest.fixture
def fila(tmp_path, monkeypatch):
    """Fila com comandos de mentira (python -c), sem treinar nada."""
    scripts = {
        "treino": "print('Run salvo em: outputs/runs/2026-12-13_120000')",
        "testes": "import time; time.sleep(60)",
        "avaliacao": "import sys; sys.exit(3)",
    }
    monkeypatch.setattr(
        mod_jobs, "montar_comando", lambda tipo, p: [sys.executable, "-c", scripts[tipo]]
    )
    from pathlib import Path

    return FilaDeJobs(tmp_path / "jobs", cwd=Path(__file__).resolve().parents[1])


def test_job_concluido_grava_log_e_run(fila):
    job = fila.criar("treino", ParametrosJob())
    job = _esperar(fila, job.job_id, {"concluido", "falhou"})
    assert job.estado == "concluido" and job.codigo_saida == 0
    assert job.run_id == "2026-12-13_120000"
    assert "Run salvo em" in fila.log(job.job_id).texto


def test_job_que_falha_e_fila_um_por_vez(fila):
    lento = fila.criar("testes", ParametrosJob())
    falho = fila.criar("avaliacao", ParametrosJob())
    assert fila.ler(lento.job_id).estado == "rodando"
    assert fila.ler(falho.job_id).estado == "na_fila"
    cancelado = fila.cancelar(lento.job_id)
    assert cancelado.estado == "cancelado"
    job = _esperar(fila, falho.job_id, {"concluido", "falhou"})
    assert (job.estado, job.codigo_saida) == ("falhou", 3)


# ── API (mesmas operações no HTTP e no MCP) ───────────────────


def test_api_expoe_todas_as_operacoes(repo, monkeypatch):
    monkeypatch.setattr(operacoes, "repositorio", repo)
    with TestClient(criar_app(com_fila=False)) as c:
        caminhos = c.get("/openapi.json").json()["paths"]
        for nome in operacoes.REGISTRO:
            assert f"/api/op/{nome}" in caminhos
        assert c.post("/api/op/listar_runs").json()["runs"][0]["run_id"] == "2026-12-13_100000"
        r = c.post("/api/op/ler_run", json={"run_id": "nao_existe"})
        assert r.status_code == 404 and "não encontrado" in r.json()["detail"]
