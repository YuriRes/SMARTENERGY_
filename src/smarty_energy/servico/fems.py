"""Dados e fazendas (FEMS) sem Postgres: catálogo, cadastro, simulação e dataset (D8).

O núcleo do FEMS (``src/fems``) fica intacto. O catálogo é o padrão do FEMS, só leitura
(mudá-lo mudaria os dados de referência); as fazendas novas ficam em
``configs/fazendas/<id>.json`` (versionadas) e a fonte de dados ``fems`` as lê como as
de referência (``dados.ler_fazenda``).
"""

from __future__ import annotations

import json
from dataclasses import asdict
from functools import lru_cache

from .. import dados
from ..data_loader import caminho_legivel
from .erros import Conflito, EntradaInvalida, NaoEncontrado
from .modelos import EntradaFazenda

ANO_PADRAO = 2025
SEED_PADRAO = 20250101
DIR_DATASETS = dados.RAIZ / "outputs" / "datasets"


def catalogo() -> dict:
    from fems.data.catalog_seed import EQUIPAMENTOS, GERADORES, TARIFA_AZUL, TARIFA_AZUL_NOME

    return {
        "equipamentos": [
            {
                "id": e.id,
                "area": e.area.value,
                "equipamento": e.equipamento,
                "potencia_kw": e.potencia_kw,
                "qtd_peq": e.qtd_peq,
                "qtd_med": e.qtd_med,
                "qtd_grande": e.qtd_grande,
                "perfil_horario": list(e.perfil),
            }
            for e in EQUIPAMENTOS
        ],
        "geracoes": [
            {
                "id": g.id,
                "tipo": g.tipo.value,
                "pot_nominal_kwp": g.pot_nominal_kwp,
                "eficiencia_pct": g.eficiencia_pct,
                "ref_conversao": g.ref_conversao,
                "gen_max_kw": g.gen_max_kw,
                "gen_min_kw": g.gen_min_kw,
            }
            for g in GERADORES
        ],
        "tarifa_nome": TARIFA_AZUL_NOME,
        "tarifa": [
            {"hora": t.hora, "preco_kwh": t.preco_kwh, "tipo": t.tipo.value} for t in TARIFA_AZUL
        ],
    }


def _ids() -> list[str]:
    return sorted(dados.FAZENDAS_REFERENCIA) + sorted(
        p.stem for p in dados.DIR_FAZENDAS.glob("*.json")
    )


def _cadastro(fazenda_id: str) -> dict:
    try:
        return dados.ler_fazenda(fazenda_id)
    except ValueError as e:
        raise NaoEncontrado(str(e)) from None


def _ano_seed(cad: dict) -> tuple[int, int]:
    return cad.get("ano", ANO_PADRAO), cad.get("seed", SEED_PADRAO)


def _versao(fazenda_id: str) -> float:
    """Data de modificação do cadastro (0 nas de referência): invalida o cache."""
    arquivo = dados.DIR_FAZENDAS / f"{fazenda_id}.json"
    return arquivo.stat().st_mtime if arquivo.is_file() else 0.0


@lru_cache(maxsize=16)
def _simular(fazenda_id: str, _versao: float):
    from fems.data.clima import carregar_clima

    ano, seed = _ano_seed(_cadastro(fazenda_id))
    return dados.simular_fems(fazenda_id, ano, seed, carregar_clima(ano))


def simular(fazenda_id: str):
    """SimResult anual do FEMS (cacheado enquanto o cadastro não muda)."""
    _cadastro(fazenda_id)
    return _simular(fazenda_id, _versao(fazenda_id))


def _porte(cad: dict) -> str:
    from fems.domain.configuration.enums import Porte

    return Porte[cad["porte"]].value


def fazenda(fazenda_id: str) -> dict:
    cad = _cadastro(fazenda_id)
    ano, seed = _ano_seed(cad)
    return {
        "id": fazenda_id,
        "nome": cad["nome"],
        "tamanho_ha": cad["tamanho_ha"],
        "tipo": _porte(cad),
        "tem_escritorio": cad.get("tem_escritorio", True),
        "tem_cozinha": cad.get("tem_cozinha", True),
        "tem_quarto": cad.get("tem_quarto", True),
        "tem_irrigacao": cad.get("tem_irrigacao", True),
        "id_solar": cad.get("id_solar"),
        "id_eolica": cad.get("id_eolica"),
        "id_bateria": cad.get("id_bateria", "BAT-001"),
        "seed": seed,
        "ano": ano,
        "overrides": cad.get("overrides", []),
        "referencia": fazenda_id in dados.FAZENDAS_REFERENCIA,
        "cargas": [
            {
                "carga": c.carga,
                "tipo": c.tipo.value,
                "cons_max_kw": c.cons_max_kw,
                "cons_min_kw": c.cons_min_kw,
                "status": c.status.value,
            }
            for c in simular(fazenda_id).cargas
        ],
    }


def listar() -> list[dict]:
    return [fazenda(i) for i in _ids()]


def criar(entrada: EntradaFazenda) -> dict:
    """Valida contra o catálogo e grava configs/fazendas/<FAZ-NNN>.json."""
    from fems.data.catalog_seed import EQUIPAMENTOS, GERADORES
    from fems.domain.configuration.enums import Porte
    from fems.domain.instance.fazenda import gerar_id_fazenda

    geradores = {g.id: g.tipo.value for g in GERADORES}
    for campo, tipo in (("id_solar", "solar_fv"), ("id_eolica", "eolica")):
        valor = getattr(entrada, campo)
        if valor and geradores.get(valor) != tipo:
            raise EntradaInvalida(f"{campo}: {valor!r} não é um gerador {tipo} do catálogo.")
    equipamentos = {e.id for e in EQUIPAMENTOS}
    for o in entrada.overrides:
        if o.equipamento_id not in equipamentos:
            raise EntradaInvalida(f"Equipamento {o.equipamento_id!r} não está no catálogo.")

    novo_id = gerar_id_fazenda(_ids())
    cad = entrada.model_dump(exclude={"tipo"})
    cad["porte"] = Porte(entrada.tipo).name
    cad["overrides"] = [o.model_dump(exclude_none=True) for o in entrada.overrides]
    dados.DIR_FAZENDAS.mkdir(parents=True, exist_ok=True)
    (dados.DIR_FAZENDAS / f"{novo_id}.json").write_text(
        json.dumps(cad, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return fazenda(novo_id)


def apagar(fazenda_id: str) -> None:
    if fazenda_id in dados.FAZENDAS_REFERENCIA:
        raise Conflito(f"{fazenda_id} é fazenda de referência e não pode ser apagada.")
    arquivo = dados.DIR_FAZENDAS / f"{fazenda_id}.json"
    if not arquivo.is_file():
        raise NaoEncontrado(f"Fazenda {fazenda_id!r} não existe.")
    arquivo.unlink()


def resumo(fazenda_id: str) -> dict:
    r = simular(fazenda_id)
    return {
        "resumo": [asdict(m) for m in r.resumo],
        "ranking": {
            area.value: [
                {
                    "area": i.area.value,
                    "equipamento_id": i.equipamento_id,
                    "equipamento": i.equipamento,
                    "kwh_ano": i.kwh_ano,
                    "pct_area": i.pct_area,
                    "custo_ano": i.custo_ano,
                }
                for i in itens
            ]
            for area, itens in r.ranking.items()
        },
    }


def serie(fazenda_id: str, mes: int) -> list[dict]:
    return [
        {
            "id_fazenda": f.id_fazenda,
            "data_hora": f.data_hora.isoformat(),
            "mes": f.mes,
            "hora": f.hora,
            "consumo_kwh": f.consumo_kwh,
            "geracao_kwh": f.geracao_kwh,
            "saldo_rede_kwh": f.saldo_rede_kwh,
            "tarifa_rs": f.tarifa_rs,
            "custo_rs": f.custo_rs,
            "tipo_horario": f.tipo_horario.value,
            "bateria_descarga_kwh": f.bateria_descarga_kwh,
            "saldo_liquido_kwh": f.saldo_liquido_kwh,
        }
        for f in simular(fazenda_id).fatura
        if f.mes == mes
    ]


def gerar_dataset(fazenda_id: str, ano: int | None, seed: int | None) -> dict:
    """Grava consumo/geracao/consumo_fatura.parquet em outputs/datasets/<id>_<ano>_<seed>/."""
    cad_ano, cad_seed = _ano_seed(_cadastro(fazenda_id))
    ano, seed = ano or cad_ano, seed if seed is not None else cad_seed
    car, ger, fat = dados.tabelas_fems(fazenda_id, ano, seed)
    pasta = DIR_DATASETS / f"{fazenda_id}_{ano}_{seed}"
    pasta.mkdir(parents=True, exist_ok=True)
    for nome, df in (("consumo", car), ("geracao", ger), ("consumo_fatura", fat)):
        df.to_parquet(pasta / f"{nome}.parquet", index=False)
    return {
        "caminho": caminho_legivel(pasta),
        "arquivos": sorted(p.name for p in pasta.iterdir()),
        "dias": int(car["data_hora"].dt.normalize().nunique()),
    }
