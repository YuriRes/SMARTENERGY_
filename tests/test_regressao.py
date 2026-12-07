"""Testes de regressão: números de referência do comportamento atual.

Criados na etapa 2 (rede de segurança). Qualquer refatoração que mude a física,
os controladores de referência ou o treino faz estes testes falharem. Se a mudança
for intencional, atualize as referências com `scripts/atualizar_referencias.py`
no mesmo PR e explique o motivo (ADR quando mudar física, recompensa, estados ou
ações; ver ADR-0001).

Referências geradas em 07/12/2026 sobre o commit da fundação, base FEMS FAZ-002.
"""

import copy
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from smarty_energy.agents import construir_agentes
from smarty_energy.config import CONFIG
from smarty_energy.data_loader import carregar_dados
from smarty_energy.evaluation import (
    rodar_heuristico_mes,
    rodar_rl_mes,
    rodar_sem_agente_mes,
)
from smarty_energy.training import treinar

RAIZ = Path(__file__).resolve().parents[1]
REF = json.loads((RAIZ / "tests" / "referencias" / "regressao_fems_jan.json").read_text())
TOL = 1e-6  # relativa


def impressao(historicos: list[list[dict]]) -> dict[str, float]:
    """Soma, em todas as horas, de cada campo numérico do histórico do ambiente."""
    tot: dict[str, float] = {}
    for hist in historicos:
        for h in hist:
            for k, v in h.items():
                if isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, bool):
                    tot[k] = tot.get(k, 0.0) + float(v)
    return {k: round(v, 6) for k, v in sorted(tot.items())}


def comparar(obtido: dict[str, float], esperado: dict[str, float]) -> None:
    assert obtido.keys() == esperado.keys(), "campos do histórico mudaram"
    diferentes = {
        k: (obtido[k], esperado[k])
        for k in esperado
        if obtido[k] != pytest.approx(esperado[k], rel=TOL, abs=1e-6)
    }
    assert not diferentes, f"valores mudaram (obtido, esperado): {diferentes}"


@pytest.fixture(scope="module")
def base_jan():
    dias, tarifa = carregar_dados()
    assert len(dias) == REF["n_dias"]
    return dias, tarifa


def test_regressao_sem_agente(base_jan):
    dias, tarifa = base_jan
    comparar(impressao(rodar_sem_agente_mes(dias, tarifa)), REF["sem_agente"])


def test_regressao_heuristico(base_jan):
    dias, tarifa = base_jan
    comparar(impressao(rodar_heuristico_mes(dias, tarifa)), REF["heuristico"])


def test_regressao_treino_curto(base_jan):
    """300 episódios em 7 dias, seed 42: o treino e a política greedy não mudam."""
    dias, tarifa = base_jan
    np.random.seed(42)
    cfg = copy.deepcopy(CONFIG)
    cfg["n_episodios"] = 300
    cfg["epsilon_decay"] = (cfg["epsilon_final"] / cfg["epsilon_inicial"]) ** (1 / 300)
    agentes = construir_agentes(cfg)
    treinar(dias[:7], tarifa, agentes, cfg, log=lambda _m: None)
    comparar(impressao(rodar_rl_mes(dias[:7], tarifa, agentes)), REF["rl_300ep_7dias"])


def test_regressao_tabela_ii_base_e_regras():
    """Caso base e regras nos 92 dias de teste batem com a Tabela II publicada."""
    sys.path.insert(0, str(RAIZ / "scripts" / "protocolo"))
    from comum import carregar_split

    _, teste, tarifa = carregar_split()

    def custo_medio(hist):
        return float(np.mean([sum(h["custo_r"] for h in d) for d in hist]))

    assert custo_medio(rodar_sem_agente_mes(teste, tarifa)) == pytest.approx(116.186155, abs=1e-5)
    assert custo_medio(rodar_heuristico_mes(teste, tarifa)) == pytest.approx(103.235553, abs=1e-5)
