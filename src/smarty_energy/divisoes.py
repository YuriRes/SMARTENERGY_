"""Divisões nomeadas dos dias em treino, validação (seleção do checkpoint) e teste.

Uma divisão é definida por meses inteiros (ADR-0004). O nome vai para o rastro do run;
novas divisões entram aqui, cada uma com sua ADR.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Divisao:
    """Meses de cada conjunto. Sem meses de validação, a seleção usa 1 a cada 3 dias do treino."""

    treino: tuple[int, ...]
    validacao: tuple[int, ...]
    teste: tuple[int, ...]
    descricao: str

    @property
    def validacao_separada(self) -> bool:
        """True quando o checkpoint é escolhido em dias fora do treino."""
        return bool(self.validacao)


DIVISOES: dict[str, Divisao] = {
    "fems-2025-mensal": Divisao(
        treino=tuple(range(1, 9)),
        validacao=(9,),
        teste=(10, 11, 12),
        descricao="ADR-0004: treino jan–ago, validação set, teste out–dez.",
    ),
    "tabela-ii-icit": Divisao(
        treino=tuple(range(1, 10)),
        validacao=(),
        teste=(10, 11, 12),
        descricao=(
            "Protocolo da Tabela II publicada: treino jan–set, seleção em treino[::3] "
            "(contida no treino), teste out–dez."
        ),
    ),
}


def mes_do_dia(dia: pd.DataFrame) -> int:
    """Mês (1–12) de um dia do ambiente, pela coluna `data`."""
    return pd.Timestamp(dia["data"].iloc[0]).month


def dividir(dias: list[pd.DataFrame], nome: str) -> dict[str, list[pd.DataFrame]]:
    """Separa `dias` nos conjuntos da divisão `nome`, preservando a ordem cronológica."""
    if nome not in DIVISOES:
        raise ValueError(f"Divisão desconhecida: {nome!r}. Disponíveis: {sorted(DIVISOES)}")
    d = DIVISOES[nome]
    meses = [mes_do_dia(x) for x in dias]
    partes = {
        conjunto: [x for x, m in zip(dias, meses, strict=True) if m in getattr(d, conjunto)]
        for conjunto in ("treino", "validacao", "teste")
    }
    if not d.validacao_separada:
        partes["validacao"] = partes["treino"][::3]
    vazios = [c for c in ("treino", "teste") if not partes[c]]
    if vazios:
        raise ValueError(f"Divisão {nome!r} deixou vazio(s): {vazios}. A base tem os meses certos?")
    return partes
