"""Partes comuns do protocolo de avaliação (Tabela II).

Dados: FEMS FAZ-002, ano de 2025. Treino = jan–set (273 dias); teste = out–dez (92 dias).
Saída: PROTOCOLO_SAIDA_DIR (padrão outputs/protocolo).
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
_saida = Path(os.getenv("PROTOCOLO_SAIDA_DIR", "outputs/protocolo"))
SAIDA_DIR = _saida if _saida.is_absolute() else ROOT / _saida


from smarty_energy.config import CONFIG
from smarty_energy.metrics import metricas_dia

MAQUINAS = (
    "pivo_kw_consumido",
    "captacao_kw_consumido",
    "sede_kw_consumido",
    "silo_kw_consumido",
    "secador_kw_consumido",
)


def nome_arquivo(s: str) -> str:
    return s.replace("/", "_").replace(":", "_")


def carregar_split():
    """(treino, teste, tarifa) do FEMS FAZ-002 em 2025, divisão `tabela-ii-icit` (teste = 92 dias)."""
    from smarty_energy.dados import criar_fonte
    from smarty_energy.divisoes import dividir

    base = criar_fonte("fems-parquet", caminho=str(ROOT / "dados" / "fems_faz_002")).carregar()
    partes = dividir(base.dias, "tabela-ii-icit")
    assert len(partes["teste"]) == 92, f"esperava 92 dias de teste, veio {len(partes['teste'])}"
    return partes["treino"], partes["teste"], base.tarifa_24h


def metricas(hist, tarifa, t_decisao_s):
    """Métricas de um dia simulado (24 passos de env.historico)."""
    m = metricas_dia(hist)
    nao_suprida = sum(max(0.0, sum(h[k] for k in MAQUINAS) - h["consumo_kw"]) for h in hist)
    return {
        "custo": m["custo_total_r"],
        "irrigacao_ok": sum(1 for h in hist if h["pivo_kw_consumido"] > 1e-6)
        >= CONFIG["pivo_horas_alvo"],
        "import_ponta": sum(h["importacao"] for h in hist if tarifa[h["hora"]] > 0.9),
        "exportacao": m["energia_exportada"],
        "autoconsumo_pct": 100 * m["autoconsumo"],
        "nao_suprida_teto": nao_suprida,
        "viol_soc_h": m["violacoes_soc"],
        "t_decisao_ms": 1000 * t_decisao_s,
    }
