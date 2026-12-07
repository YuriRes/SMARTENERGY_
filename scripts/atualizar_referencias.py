"""Regenera tests/referencias/regressao_fems_jan.json.

Use só quando uma mudança de comportamento for intencional, no mesmo PR que a
explica (ver tests/test_regressao.py e ADR-0001). Os números da Tabela II
(caso base e regras) ficam fixos no próprio teste.

Uso:  PYTHONPATH=src python scripts/atualizar_referencias.py
"""

import copy
import json
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tests"))

from test_regressao import impressao  # noqa: E402

from smarty_energy.agents import construir_agentes  # noqa: E402
from smarty_energy.config import CONFIG  # noqa: E402
from smarty_energy.data_loader import carregar_dados  # noqa: E402
from smarty_energy.evaluation import (  # noqa: E402
    rodar_heuristico_mes,
    rodar_rl_mes,
    rodar_sem_agente_mes,
)
from smarty_energy.training import treinar  # noqa: E402


def main() -> None:
    dias, tarifa = carregar_dados()
    ref = {
        "n_dias": len(dias),
        "sem_agente": impressao(rodar_sem_agente_mes(dias, tarifa)),
        "heuristico": impressao(rodar_heuristico_mes(dias, tarifa)),
    }
    np.random.seed(42)
    cfg = copy.deepcopy(CONFIG)
    cfg["n_episodios"] = 300
    cfg["epsilon_decay"] = (cfg["epsilon_final"] / cfg["epsilon_inicial"]) ** (1 / 300)
    agentes = construir_agentes(cfg)
    treinar(dias[:7], tarifa, agentes, cfg, log=lambda _m: None)
    ref["rl_300ep_7dias"] = impressao(rodar_rl_mes(dias[:7], tarifa, agentes))
    destino = RAIZ / "tests" / "referencias" / "regressao_fems_jan.json"
    destino.write_text(json.dumps(ref, indent=1) + "\n")
    print(f"Referências gravadas em {destino}")


if __name__ == "__main__":
    main()
