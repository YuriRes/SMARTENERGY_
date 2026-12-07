"""Testes da configuração tipada (etapa 4)."""

from pathlib import Path

import pytest

from smarty_energy.config import CONFIG, Config, carregar_config

RAIZ = Path(__file__).resolve().parents[1]


def test_padroes_iguais_ao_config_global():
    assert Config().como_dict() == CONFIG


def test_de_dict_rejeita_chave_desconhecida():
    with pytest.raises(ValueError):
        Config.de_dict({"chave_que_nao_existe": 1})


def test_de_dict_rejeita_tipo_errado():
    with pytest.raises(ValueError):
        Config.de_dict({"alpha": "0.1"})
    with pytest.raises(ValueError):
        Config.de_dict({"alpha": True})


def test_de_dict_campo_inteiro_exige_inteiro():
    with pytest.raises(ValueError):
        Config.de_dict({"n_episodios": 10.5})
    assert Config.de_dict({"n_episodios": 10}).n_episodios == 10


def test_de_dict_converte_inteiro_em_float():
    cfg = Config.de_dict({"alpha": 1})
    assert cfg.alpha == 1.0 and isinstance(cfg.alpha, float)


def test_carregar_config_sobrescreve_so_o_informado(tmp_path):
    arq = tmp_path / "exp.toml"
    arq.write_text("n_episodios = 500\nw_custo = 2.5\n", encoding="utf-8")
    cfg = carregar_config(arq)
    assert cfg["n_episodios"] == 500 and cfg["w_custo"] == 2.5
    assert {k: v for k, v in cfg.items() if k not in ("n_episodios", "w_custo")} == {
        k: v for k, v in CONFIG.items() if k not in ("n_episodios", "w_custo")
    }


def test_exemplo_versionado_carrega():
    cfg = carregar_config(RAIZ / "configs" / "exemplo.toml")
    assert cfg["n_episodios"] == 20000
