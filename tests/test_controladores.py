"""Contrato dos controladores e laço único de simulação (etapa 6)."""

import pytest

from smarty_energy import simulated_annealing as sa
from smarty_energy.config import CONFIG
from smarty_energy.controladores import (
    CONTROLADORES,
    ControladorPlano,
    ControladorRegras,
)
from smarty_energy.evaluation import rodar_heuristico, simular_dia, simular_dias


def test_config_global_e_so_leitura():
    with pytest.raises(TypeError):
        CONFIG["w_custo"] = 1.0  # ADR-0006
    copia = dict(CONFIG)
    copia["w_custo"] = 1.0
    assert CONFIG["w_custo"] != 1.0


def test_registro_de_controladores():
    assert set(CONTROLADORES) == {"sem-agente", "regras", "rl", "llm", "plano"}


def test_atalho_e_laco_unico_dao_o_mesmo_historico(dias_reais, tarifa_real):
    via_atalho = rodar_heuristico(dias_reais[0], tarifa_real, 40.0)
    via_laco = simular_dia(ControladorRegras(CONFIG), dias_reais[0], tarifa_real, CONFIG, 40.0)
    assert via_atalho == via_laco


def test_simular_dias_propaga_soc(dias_reais, tarifa_real):
    hist = simular_dias(ControladorRegras(CONFIG), dias_reais[:3], tarifa_real, CONFIG)
    assert len(hist) == 3
    assert hist[1][0]["soc"] is not None


@pytest.fixture
def sa_curto(monkeypatch):
    monkeypatch.setitem(sa.SA, "N_NIVEIS", 30)
    monkeypatch.setitem(sa.SA, "L_CADEIA", 20)
    monkeypatch.setitem(sa.SA, "N_AMOSTRAS_T0", 30)
    monkeypatch.setitem(sa.SA, "N_REINICIOS", 1)


def test_plano_do_sa_no_laco_unico_reproduz_o_sa(dias_reais, tarifa_real, sa_curto):
    """O SA usa a mesma física: seu plano, executado pelo laço único, dá o mesmo dia."""
    res = sa.otimizar_dias([dias_reais[0]], tarifa_real, CONFIG, soc_inicial=40.0, verbose=False)[0]
    hist = simular_dia(ControladorPlano(res["plano"]), dias_reais[0], tarifa_real, CONFIG, 40.0)
    assert sum(h["custo_r"] for h in hist) == pytest.approx(
        sum(h["custo_r"] for h in res["historico"]), abs=1e-9
    )
    assert [h["soc"] for h in hist] == pytest.approx([h["soc"] for h in res["historico"]])
