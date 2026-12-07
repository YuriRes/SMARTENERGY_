"""Controladores: quem decide as três ações a cada hora.

Todo controlador cumpre o contrato `Controlador`: recebe o ambiente e o estado da hora
e devolve ``(a_arm, a_cons, a_ger)``. Todos rodam pelo mesmo laço
(`evaluation.simular_dia`), com a mesma física, os mesmos dias e o mesmo SOC.
Um controlador novo entra aqui e no registro `CONTROLADORES`.
"""

from __future__ import annotations

from typing import Protocol

from .agents import AgentesHeuristicos, SemAgente
from .config import CONFIG

Acoes = tuple[int, int, int]


class Controlador(Protocol):
    """Contrato: decide as ações da hora a partir do ambiente e do estado."""

    nome: str

    def decidir(self, env, est: dict) -> Acoes: ...


class ControladorSemAgente:
    """A fazenda como está hoje: bateria inerte, teto liberal, pivô tardio."""

    nome = "sem-agente"

    def __init__(self, cfg: dict = CONFIG):
        self._agente = SemAgente(cfg)

    def decidir(self, env, est: dict) -> Acoes:
        """Ações fixas do `SemAgente`."""
        return self._agente.agir(est)


class ControladorRegras:
    """Regras fixas (`AgentesHeuristicos`): a referência C1."""

    nome = "regras"

    def __init__(self, cfg: dict = CONFIG):
        self._agentes = AgentesHeuristicos(cfg)

    def decidir(self, env, est: dict) -> Acoes:
        """Ações das regras para o estado da hora."""
        return self._agentes.agir(est)


class ControladorRL:
    """Os três agentes IQL treinados, em modo guloso (sem exploração)."""

    nome = "rl"

    def __init__(self, agentes: dict):
        self.agentes = agentes

    def decidir(self, env, est: dict) -> Acoes:
        """Ação de maior valor de cada agente no estado discretizado."""
        s = env.discretizar(est)
        return (
            self.agentes["armazenamento"].agir(s, explorando=False),
            self.agentes["consumo"].agir(s, explorando=False),
            self.agentes["gerente"].agir(s, explorando=False),
        )


class ControladorLLM:
    """Uma política de LLM (`llm_policy.PoliticaLLM` ou compatível, com `agir(est)`)."""

    nome = "llm"

    def __init__(self, politica):
        self.politica = politica

    def decidir(self, env, est: dict) -> Acoes:
        """Delegada à política; métricas operacionais ficam em `politica.eventos`."""
        return tuple(self.politica.agir(est))


class ControladorPlano:
    """Executa um plano pronto de 24 horas (ex.: o plano do SA, que tem previsão perfeita)."""

    nome = "plano"

    def __init__(self, plano: list[list[int]] | list[tuple[int, int, int]]):
        self.plano = plano

    def decidir(self, env, est: dict) -> Acoes:
        """Ações do plano para a hora do estado."""
        a = self.plano[est["hora"]]
        return int(a[0]), int(a[1]), int(a[2])


CONTROLADORES: dict[str, type] = {
    c.nome: c
    for c in (
        ControladorSemAgente,
        ControladorRegras,
        ControladorRL,
        ControladorLLM,
        ControladorPlano,
    )
}
