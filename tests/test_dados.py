"""Contrato das fontes de dados e divisões nomeadas (etapa 5)."""

import numpy as np
import pandas as pd
import pytest

from smarty_energy.config import carregar_secao_dados
from smarty_energy.dados import COLUNAS_DIA, FONTES, criar_fonte
from smarty_energy.data_loader import caminho_legivel
from smarty_energy.divisoes import APELIDOS, DIVISOES, dividir, mes_do_dia, resolver


@pytest.fixture(scope="module")
def parquet():
    return criar_fonte("fems-parquet").carregar()


@pytest.fixture(scope="module")
def gerado():
    return criar_fonte("fems").carregar()


def _confere_contrato(base):
    assert base.tarifa_24h.shape == (24,)
    assert base.meta["fonte"] and base.meta["id_fazenda"]
    for dia in base.dias:
        assert tuple(dia.columns) == COLUNAS_DIA
        assert len(dia) == 24 and list(dia["hora"]) == list(range(24))
        assert dia["data"].nunique() == 1
        numericas = dia.drop(columns=["hora", "data"])
        assert np.isfinite(numericas.to_numpy()).all() and (numericas >= 0).all().all()


def test_fontes_fems_cumprem_o_contrato(parquet, gerado):
    _confere_contrato(parquet)
    _confere_contrato(gerado)
    assert len(parquet.dias) == 365


def test_fems_gerado_reproduz_o_parquet_versionado(parquet, gerado):
    assert np.array_equal(parquet.tarifa_24h, gerado.tarifa_24h)
    for a, b in zip(parquet.dias, gerado.dias, strict=True):
        pd.testing.assert_frame_equal(a, b)


def test_fonte_planilha_cumpre_o_contrato(tmp_path, parquet):
    """Planilha no formato da base v8 montada a partir de 2 dias do FEMS."""
    linhas_ger, linhas_car = [], []
    for dia in parquet.dias[:2]:
        for _, h in dia.iterrows():
            dh = h["data"] + pd.Timedelta(hours=int(h["hora"]))
            base = {"ID_Fazenda": "FAZ-X", "Data_Hora": dh, "Hora": int(h["hora"])}
            linhas_ger += [
                {**base, "Tipo": "Solar FV", "Energia_Gerada_kWh": h["solar_kw"]},
                {**base, "Tipo": "Eólica", "Energia_Gerada_kWh": h["eolico_kw"]},
            ]
            for carga, tipo, col in (
                ("Pivô", "Agrícola", "pivo_kw"),
                ("Bomba_Aux", "Agrícola", "captacao_kw"),
                ("Secadora", "Agrícola", "secador_kw"),
                ("Quadro_Auto", "Agrícola", "silo_kw"),
                ("Escritório", "Sede", "sede_kw"),
            ):
                linhas_car.append({**base, "Carga": carga, "Tipo": tipo, "Consumo_kWh": h[col]})
    tarifa = pd.DataFrame(
        {"Hora": [f"{h:02d}:00" for h in range(24)], "Energia_R$/kWh": parquet.tarifa_24h}
    )
    arq = tmp_path / "base.xlsx"
    with pd.ExcelWriter(arq) as w:
        tarifa.to_excel(w, sheet_name="Tarifa", index=False)
        pd.DataFrame(linhas_ger).to_excel(w, sheet_name="Geracao", index=False)
        pd.DataFrame(linhas_car).to_excel(w, sheet_name="Cargas", index=False)
    base = criar_fonte("planilha", caminho=str(arq), fazenda="FAZ-X").carregar()
    _confere_contrato(base)
    for a, b in zip(base.dias, parquet.dias[:2], strict=False):
        pd.testing.assert_frame_equal(
            a.drop(columns="data"), b.drop(columns="data"), check_dtype=False
        )


def test_fonte_desconhecida_e_planilha_sem_caminho():
    with pytest.raises(ValueError):
        criar_fonte("nao-existe")
    with pytest.raises(ValueError):
        criar_fonte("planilha").carregar()
    assert set(FONTES) == {"fems", "fems-parquet", "planilha"}


@pytest.mark.parametrize(
    "nome,tamanhos",
    [("padrao", (243, 30, 92)), ("artigo-icit", (273, 91, 92))],
)
def test_divisoes_por_mes(parquet, nome, tamanhos):
    partes = dividir(parquet.dias, nome)
    assert tuple(len(partes[c]) for c in ("treino", "validacao", "teste")) == tamanhos
    d = DIVISOES[nome]
    assert {mes_do_dia(x) for x in partes["teste"]} == set(d.teste)
    assert {mes_do_dia(x) for x in partes["treino"]} == set(d.treino)
    if d.validacao_separada:
        datas_treino = {x["data"].iloc[0] for x in partes["treino"]}
        assert not any(x["data"].iloc[0] in datas_treino for x in partes["validacao"])


def test_resumo_diz_os_meses():
    assert DIVISOES["padrao"].resumo == "treino jan–ago · validação set · teste out–dez"
    assert DIVISOES["artigo-icit"].resumo == (
        "treino jan–set · validação 1 a cada 3 dias do treino · teste out–dez"
    )


def test_nomes_antigos_continuam_aceitos(parquet):
    assert resolver("fems-2025-mensal") == "padrao"
    assert resolver("tabela-ii-icit") == "artigo-icit"
    assert set(APELIDOS.values()) <= set(DIVISOES)
    antigo, novo = dividir(parquet.dias, "fems-2025-mensal"), dividir(parquet.dias, "padrao")
    assert {c: len(v) for c, v in antigo.items()} == {c: len(v) for c, v in novo.items()}
    with pytest.raises(ValueError):
        resolver("nao-existe")


def test_divisao_com_base_de_um_mes_falha(parquet):
    with pytest.raises(ValueError):
        dividir(parquet.dias[:31], "padrao")


def test_secao_dados_do_toml(tmp_path):
    arq = tmp_path / "exp.toml"
    arq.write_text('n_episodios = 10\n[dados]\nfonte = "fems"\ndivisao = "padrao"\n')
    assert carregar_secao_dados(arq) == {"fonte": "fems", "divisao": "padrao"}
    arq.write_text('[dados]\nfonte_errada = "x"\n')
    with pytest.raises(ValueError):
        carregar_secao_dados(arq)


def test_caminho_legivel_nao_grava_caminho_pessoal():
    from smarty_energy.dados import RAIZ

    assert caminho_legivel(RAIZ / "dados" / "fems_faz_002") == "dados/fems_faz_002"
    assert caminho_legivel("/tmp/outra") == "/tmp/outra"
