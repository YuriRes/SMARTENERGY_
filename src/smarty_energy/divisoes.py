"""Divisões nomeadas dos dias em treino, validação (seleção do checkpoint) e teste.

Uma divisão é definida por meses inteiros (ADR-0004). O nome é a proporção aproximada de dias
em treino/validação/teste num ano (ex.: ``67-8-25``); sem validação separada, só treino/teste
(``75-25``). O nome vai para o rastro do run;
novas divisões entram aqui, cada uma com sua ADR. Nomes antigos continuam aceitos por
`APELIDOS` (runs gravados antes da renomeação), mas `resolver` devolve sempre o nome atual.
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
    def resumo(self) -> str:
        """Meses de cada conjunto em uma linha, para telas e logs."""
        val = _faixa(self.validacao) if self.validacao else "1 a cada 3 dias do treino"
        return f"treino {_faixa(self.treino)} · validação {val} · teste {_faixa(self.teste)}"

    @property
    def validacao_separada(self) -> bool:
        """True quando o checkpoint é escolhido em dias fora do treino."""
        return bool(self.validacao)


_MESES = ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")


def _faixa(meses: tuple[int, ...]) -> str:
    """(1, 2, …, 8) -> 'jan–ago'; (9,) -> 'set'. Supõe meses consecutivos."""
    ini, fim = _MESES[meses[0] - 1], _MESES[meses[-1] - 1]
    return ini if ini == fim else f"{ini}–{fim}"


# Proporções sobre os 365 dias de 2025: 243/30/92 dias -> 67/8/25; 273/92 -> 75/25.
DIVISOES: dict[str, Divisao] = {
    "67-8-25": Divisao(
        treino=tuple(range(1, 9)),
        validacao=(9,),
        teste=(10, 11, 12),
        descricao="ADR-0004: treino jan–ago, validação set, teste out–dez (antes fems-2025-mensal).",
    ),
    "75-25": Divisao(
        treino=tuple(range(1, 10)),
        validacao=(),
        teste=(10, 11, 12),
        descricao=(
            "Protocolo da Tabela II do artigo: treino jan–set, seleção em treino[::3] "
            "(contida no treino), teste out–dez (antes tabela-ii-icit)."
        ),
    ),
}

# Nomes antigos -> nomes atuais. Mantidos para configs e runs gravados antes da renomeação.
APELIDOS: dict[str, str] = {
    "fems-2025-mensal": "67-8-25",
    "tabela-ii-icit": "75-25",
}


def resolver(nome: str) -> str:
    """Nome atual da divisão `nome` (aceita apelidos antigos). Erro se não existir."""
    nome = APELIDOS.get(nome, nome)
    if nome not in DIVISOES:
        raise ValueError(f"Divisão desconhecida: {nome!r}. Disponíveis: {sorted(DIVISOES)}")
    return nome


def mes_do_dia(dia: pd.DataFrame) -> int:
    """Mês (1–12) de um dia do ambiente, pela coluna `data`."""
    return pd.Timestamp(dia["data"].iloc[0]).month


def dividir(dias: list[pd.DataFrame], nome: str) -> dict[str, list[pd.DataFrame]]:
    """Separa `dias` nos conjuntos da divisão `nome`, preservando a ordem cronológica."""
    nome = resolver(nome)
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
