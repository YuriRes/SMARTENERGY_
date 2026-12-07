"""Contabilidade de créditos solares e índice de estresse financeiro.

Faz parte do ambiente (o `FazendaEnergyEnv` mantém uma instância), não é um agente
que decide ações. Saiu de `agents.py` na etapa 7 para que o ambiente não dependa
da camada de agentes.
"""

from .config import CONFIG


class AgenteFinanceiro:
    """Implementa a lógica de monitoramento de custos e créditos solares.

    Traduz o cenário econômico em um 'Índice de Estresse Financeiro' (0-100).
    """

    def __init__(self, cfg: dict = CONFIG):
        self.cfg = cfg
        self.saldo_creditos = cfg["credito_inicial_kwh"]

    def calcular_estresse(self, tarifa: float, consumo_atual: float) -> float:
        """Calcula o estresse financeiro baseado na tarifa e saldo de créditos."""
        # Baseline de estresse pela tarifa
        limiar = self.cfg["tarifa_estresse_limiar"]
        stress_tarifa = 70.0 if tarifa >= limiar else (tarifa / limiar) * 50.0

        # Penalidade por baixo saldo de créditos
        pen_credito = 30.0 if self.saldo_creditos < 20 else 0.0

        # Agrava se consumo está alto no pico
        agravante = 10.0 if (tarifa >= limiar and consumo_atual > 25.0) else 0.0

        return min(100.0, stress_tarifa + pen_credito + agravante)

    def atualizar_saldo(self, rede_kwh: float, excedente_kwh: float) -> None:
        """Atualiza o saldo de créditos (simplificado: 1 para 1)."""
        # Em um cenário real, haveria taxas de disponibilidade e impostos (TUSD/TE)
        self.saldo_creditos += excedente_kwh
        self.saldo_creditos -= rede_kwh
        self.saldo_creditos = max(0.0, self.saldo_creditos)
