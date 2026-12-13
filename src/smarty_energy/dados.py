"""Fontes de dados do ambiente: um contrato e as bases disponíveis.

Toda fonte entrega uma `Base`: os dias (um DataFrame de 24 linhas por dia, colunas
`COLUNAS_DIA`), a curva de tarifa de 24 h e metadados para o rastro do run.
As fontes registradas em `FONTES` são escolhidas pelo nome (CLI ou `[dados]` no TOML).

O FEMS fornece só dados exógenos (geração e consumo); a física controlável fica
no ambiente (ADR-0002).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

import numpy as np
import pandas as pd

from .data_loader import _carregar_fems, caminho_legivel, dias_de_planilha, dias_de_tabelas_fems

COLUNAS_DIA = (
    "hora",
    "solar_kw",
    "eolico_kw",
    "pivo_kw",
    "captacao_kw",
    "sede_kw",
    "secador_kw",
    "silo_kw",
    "data",
)
RAIZ = Path(__file__).resolve().parents[2]


@dataclass
class Base:
    """Dados carregados: dias do ambiente, tarifa horária e metadados."""

    dias: list[pd.DataFrame]
    tarifa_24h: np.ndarray
    meta: dict = field(default_factory=dict)


class FonteDeDados(Protocol):
    """Contrato de uma fonte: `carregar()` devolve uma `Base` completa."""

    def carregar(self) -> Base: ...


@dataclass
class FonteFEMS:
    """Gera os dados na hora com o núcleo do FEMS (`src/fems`), sem arquivo intermediário."""

    fazenda: str = "FAZ-002"
    ano: int = 2025
    seed: int = 20250101

    def carregar(self) -> Base:
        """Simula a fazenda no FEMS e converte para dias do ambiente."""
        car, ger, fat = tabelas_fems(self.fazenda, self.ano, self.seed)
        dias, tarifa = dias_de_tabelas_fems(car, ger, fat, self.fazenda)
        fonte = f"FEMS gerado (fazenda {self.fazenda}, ano {self.ano}, seed {self.seed})"
        return Base(dias, tarifa, {"fonte": fonte, "id_fazenda": self.fazenda})


@dataclass
class FonteParquetFEMS:
    """Dataset Parquet exportado pelo FEMS (ex.: `dados/fems_faz_002`, versionado)."""

    caminho: str = "dados/fems_faz_002"
    fazenda: str = "FAZ-002"

    def carregar(self) -> Base:
        """Lê os Parquet do diretório (relativo à raiz do projeto, se não for absoluto)."""
        caminho = _resolver(self.caminho)
        dias, tarifa = _carregar_fems(str(caminho), mes=0, id_fazenda=self.fazenda)
        fonte = f"FEMS ({caminho_legivel(caminho)})"
        return Base(dias, tarifa, {"fonte": fonte, "id_fazenda": self.fazenda})


@dataclass
class FontePlanilha:
    """Planilha local no formato da base v8 (abas Tarifa, Geracao, Cargas).

    Bases reais ficam fora do repositório; passe o caminho (ADR-0001, dados).
    """

    caminho: str = ""
    fazenda: str = "FAZ-002"

    def carregar(self) -> Base:
        """Lê a planilha e converte para dias do ambiente."""
        if not self.caminho:
            raise ValueError("A fonte 'planilha' exige o caminho do arquivo (--caminho).")
        caminho = _resolver(self.caminho)
        xl = pd.read_excel(caminho, sheet_name=None)
        dias, tarifa = dias_de_planilha(xl, self.fazenda)
        return Base(dias, tarifa, {"fonte": caminho_legivel(caminho), "id_fazenda": self.fazenda})


FONTES: dict[str, type] = {
    "fems": FonteFEMS,
    "fems-parquet": FonteParquetFEMS,
    "planilha": FontePlanilha,
}


def criar_fonte(nome: str, **parametros) -> FonteDeDados:
    """Instancia a fonte registrada `nome`; parâmetros vazios ou None ficam no padrão."""
    if nome not in FONTES:
        raise ValueError(f"Fonte desconhecida: {nome!r}. Disponíveis: {sorted(FONTES)}")
    return FONTES[nome](**{k: v for k, v in parametros.items() if v not in (None, "")})


def tabelas_fems(fazenda: str, ano: int, seed: int):
    """(consumo, geração, fatura) horários do FEMS, no formato do dataset Parquet."""
    from fems.data.clima import carregar_clima

    r = simular_fems(fazenda, ano, seed, carregar_clima(ano), detalhado=True)
    car = pd.DataFrame(
        {
            "id_fazenda": c.id_fazenda,
            "data_hora": c.data_hora,
            "mes": c.mes,
            "hora": c.hora,
            "carga": c.carga,
            "tipo": c.tipo.value,
            "consumo_kwh": c.consumo_kwh,
        }
        for c in r.cargas_horarias
    )
    ger = pd.DataFrame(
        {
            "id_fazenda": g.id_fazenda,
            "data_hora": g.data_hora,
            "mes": g.mes,
            "hora": g.hora,
            "gerador_id": g.gerador_id,
            "tipo": g.tipo.value,
            "energia_kwh": g.energia_kwh,
        }
        for g in r.geracao_horaria
    )
    fat = pd.DataFrame(
        {"data_hora": f.data_hora, "hora": f.hora, "tarifa_rs": f.tarifa_rs} for f in r.fatura
    )
    return car, ger, fat


def simular_fems(fazenda: str, ano: int, seed: int, clima, detalhado: bool = False):
    """Roda o motor do FEMS para uma fazenda (de referência ou cadastrada) com o catálogo padrão."""
    from fems.data.catalog_seed import EQUIPAMENTOS, GERADORES, TARIFA_AZUL
    from fems.domain.simulation.engine import simular_fazenda
    from fems.domain.simulation.types import OverrideSpec

    cadastro = ler_fazenda(fazenda)
    overrides = [
        OverrideSpec(
            equipamento_id=o["equipamento_id"],
            qtd=o.get("qtd"),
            potencia_kw=o.get("potencia_kw"),
        )
        for o in cadastro.get("overrides", [])
    ]
    return simular_fazenda(
        _spec_fazenda(fazenda, cadastro, ano, seed),
        EQUIPAMENTOS,
        {g.id: g for g in GERADORES},
        TARIFA_AZUL,
        clima,
        overrides,
        detalhado=detalhado,
    )


# Fazendas de referência do FEMS (mesmos parâmetros de tests/fems/test_baseline.py).
# Fazendas novas (criadas no dashboard) ficam em configs/fazendas/<id>.json, versionadas.
FAZENDAS_REFERENCIA = {
    "FAZ-001": {
        "nome": "Fazenda Boa Vista",
        "tamanho_ha": 80.0,
        "porte": "PEQUENA",
        "id_solar": "SOL-PEQ",
        "id_eolica": "EOL-PEQ",
    },
    "FAZ-002": {
        "nome": "Fazenda São Pedro",
        "tamanho_ha": 320.0,
        "porte": "MEDIA",
        "id_solar": "SOL-MED",
        "id_eolica": "EOL-MED",
    },
}
DIR_FAZENDAS = RAIZ / "configs" / "fazendas"


def ler_fazenda(fazenda: str) -> dict:
    """Cadastro de uma fazenda: de referência ou de configs/fazendas/<id>.json."""
    if fazenda in FAZENDAS_REFERENCIA:
        return FAZENDAS_REFERENCIA[fazenda]
    arquivo = DIR_FAZENDAS / f"{fazenda}.json"
    if not arquivo.is_file():
        disponiveis = sorted(FAZENDAS_REFERENCIA) + sorted(
            p.stem for p in DIR_FAZENDAS.glob("*.json")
        )
        raise ValueError(f"Fazenda desconhecida no FEMS: {fazenda!r}. Disponíveis: {disponiveis}")
    return json.loads(arquivo.read_text(encoding="utf-8"))


def _spec_fazenda(fazenda: str, f: dict, ano: int, seed: int):
    from fems.domain.configuration.enums import Porte
    from fems.domain.simulation.types import FazendaSpec

    return FazendaSpec(
        id=fazenda,
        nome=f["nome"],
        tamanho_ha=f["tamanho_ha"],
        porte=Porte[f["porte"]],
        tem_escritorio=f.get("tem_escritorio", True),
        tem_cozinha=f.get("tem_cozinha", True),
        tem_quarto=f.get("tem_quarto", True),
        tem_irrigacao=f.get("tem_irrigacao", True),
        id_solar=f["id_solar"],
        id_eolica=f["id_eolica"],
        id_bateria=f.get("id_bateria", "BAT-001"),
        tarifa="AZUL_HOROSSAZONAL",
        seed=seed,
        ano=ano,
    )


def _resolver(caminho: str | Path) -> Path:
    p = Path(caminho)
    return p if p.is_absolute() else RAIZ / p
