"""Figuras do pipeline com todas as ações possíveis dos agentes."""

import matplotlib

matplotlib.use("Agg")

from smarty_energy import visualization as viz  # noqa: E402
from smarty_energy.config import N_ACOES_ARMAZENAMENTO  # noqa: E402
from smarty_energy.data_loader import carregar_dados  # noqa: E402
from smarty_energy.evaluation import rodar_heuristico  # noqa: E402


def test_comparacao_dia_aceita_todas_as_acoes_de_armazenamento(tmp_path, monkeypatch):
    """A ação 5 (carregar da rede) quebrava o mapa de decisões (IndexError)."""
    monkeypatch.setattr(viz, "_PLOTS_DIR", tmp_path)
    dias, tarifa = carregar_dados()
    hist = rodar_heuristico(dias[0], tarifa)
    hist_rl = [dict(h, a_arm=h["hora"] % N_ACOES_ARMAZENAMENTO) for h in hist]
    viz.plot_comparacao_dia(hist, hist_rl, "01/01/2025")
    assert (tmp_path / "comparativo_dia.png").exists()
