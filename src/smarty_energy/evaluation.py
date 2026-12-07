"""Avaliação: o laço único de simulação e as métricas por dia e por período."""

import numpy as np
import pandas as pd

from .config import CONFIG
from .controladores import (
    ControladorLLM,
    ControladorRegras,
    ControladorRL,
    ControladorSemAgente,
)
from .environment import ESPACO_ESTADOS_TOTAL, FazendaEnergyEnv


def cobertura_estados(agentes: dict, total: int = ESPACO_ESTADOS_TOTAL) -> dict:
    """Fração do espaço de estados discretos visitada no treino (bloco T2).

    Estados nunca visitados são a motivação da camada de julgamento: ali o RL
    não tem política aprendida. Reporta a fração sobre o total combinatório
    (``ESPACO_ESTADOS_TOTAL``), que é um teto — a cobertura real sobre estados
    *alcançáveis* é maior, pois parte das combinações é impossível.

    Args:
        agentes : dict de ``AgenteQL`` treinados (usa as chaves das Q-tables).

    Returns:
        dict com ``visitados`` (int), ``total`` (int) e ``fracao`` (0-1).
    """
    visitados: set = set()
    for ag in agentes.values():
        visitados |= set(ag.q_table.keys())
    n = len(visitados)
    return {"visitados": n, "total": total, "fracao": n / total if total else 0.0}


def simular_dia(
    controlador,
    dados_dia: pd.DataFrame,
    tarifa_24h: np.ndarray,
    cfg: dict = CONFIG,
    soc_inicial: float | None = None,
    env_cls=FazendaEnergyEnv,
) -> list[dict]:
    """Laço único: simula um dia de 24 h com as decisões de `controlador`.

    Todos os controladores (sem agente, regras, RL, LLM, plano do SA) passam por
    aqui, com a mesma física. Devolve o histórico horário do ambiente.
    """
    env = env_cls(dados_dia, tarifa_24h, cfg)
    est = env.reset(soc_inicial=soc_inicial)
    for _ in range(24):
        est, _, done, _ = env.step(*controlador.decidir(env, est))
        if done:
            break
    return env.historico


def simular_dias(
    controlador,
    dias,
    tarifa_24h: np.ndarray,
    cfg: dict = CONFIG,
    *,
    propagar_soc: bool = True,
    soc_inicial: float | None = None,
) -> list[list[dict]]:
    """Roda `simular_dia` em todos os dias, na ordem.

    Com `propagar_soc=True`, o SoC do fim de um dia inicia o próximo, a mesma
    continuidade usada no treino (`training.treinar`). `soc_inicial` é o SoC do
    1º dia (padrão: `cfg['soc_inicial_pct']`).
    """
    resultados: list[list[dict]] = []
    soc = cfg["soc_inicial_pct"] if soc_inicial is None else soc_inicial
    for dia in dias:
        hist = simular_dia(controlador, dia, tarifa_24h, cfg, soc if propagar_soc else None)
        resultados.append(hist)
        if propagar_soc and hist:
            soc = hist[-1]["soc"]  # SoC ao fim da hora 23 → início do dia seguinte
    return resultados


# Atalhos por controlador (mesmo laço; mantidos para quem já os chama).


def rodar_sem_agente(dados_dia, tarifa_24h, soc_inicial=None, cfg: dict = CONFIG) -> list[dict]:
    """Um dia do baseline sem gestão (`ControladorSemAgente`)."""
    return simular_dia(ControladorSemAgente(cfg), dados_dia, tarifa_24h, cfg, soc_inicial)


def rodar_heuristico(dados_dia, tarifa_24h, soc_inicial=None, cfg: dict = CONFIG) -> list[dict]:
    """Um dia das regras (`ControladorRegras`)."""
    return simular_dia(ControladorRegras(cfg), dados_dia, tarifa_24h, cfg, soc_inicial)


def rodar_rl(dados_dia, tarifa_24h, agentes, soc_inicial=None, cfg: dict = CONFIG) -> list[dict]:
    """Um dia dos agentes RL em modo guloso (`ControladorRL`)."""
    return simular_dia(ControladorRL(agentes), dados_dia, tarifa_24h, cfg, soc_inicial)


def rodar_llm(dados_dia, tarifa_24h, politica, soc_inicial=None, cfg: dict = CONFIG) -> list[dict]:
    """Um dia de uma política de LLM (`ControladorLLM`); métricas em `politica.eventos`."""
    return simular_dia(ControladorLLM(politica), dados_dia, tarifa_24h, cfg, soc_inicial)


def rodar_sem_agente_mes(dias, tarifa_24h, *, propagar_soc=True, cfg=CONFIG) -> list[list[dict]]:
    """Vários dias do baseline sem gestão, com SoC propagado."""
    return simular_dias(ControladorSemAgente(cfg), dias, tarifa_24h, cfg, propagar_soc=propagar_soc)


def rodar_heuristico_mes(dias, tarifa_24h, *, propagar_soc=True, cfg=CONFIG) -> list[list[dict]]:
    """Vários dias das regras, com SoC propagado."""
    return simular_dias(ControladorRegras(cfg), dias, tarifa_24h, cfg, propagar_soc=propagar_soc)


def rodar_rl_mes(dias, tarifa_24h, agentes, *, propagar_soc=True, cfg=CONFIG) -> list[list[dict]]:
    """Vários dias dos agentes RL, com SoC propagado."""
    return simular_dias(ControladorRL(agentes), dias, tarifa_24h, cfg, propagar_soc=propagar_soc)


def rodar_llm_mes(dias, tarifa_24h, politica, *, propagar_soc=True, cfg=CONFIG) -> list[list[dict]]:
    """Vários dias de uma política de LLM, com SoC propagado."""
    return simular_dias(ControladorLLM(politica), dias, tarifa_24h, cfg, propagar_soc=propagar_soc)


def resumo_mes(
    historicos: list[list[dict]], cfg: dict = CONFIG
) -> tuple[float, float, float, float]:
    """Calcula métricas médias diárias para um mês de simulações.

    Args:
        historicos : lista de históricos diários (cada um = 24 passos)

    Returns:
        (custo_medio, rede_media, violacoes_soc_media, reward_medio)
    """
    custo = np.mean([sum(h["custo_r"] for h in hist) for hist in historicos])
    rede = np.mean([sum(h["rede_kwh"] for h in hist) for hist in historicos])
    viols = np.mean([sum(1 for h in hist if h["soc"] < cfg["soc_min_pct"]) for hist in historicos])
    reward = np.mean([sum(h["reward"] for h in hist) for hist in historicos])
    return custo, rede, viols, reward


def delta_pct(a: float, b: float) -> str:
    """Retorna variação percentual formatada de a para b."""
    return f"{((b - a) / abs(a) * 100):>+.1f} %" if a != 0 else "  n/a"


def identificar_cenarios(dias: list[pd.DataFrame]) -> dict[str, int]:
    """Identifica os índices dos três cenários de interesse.

    Returns:
        dict com chaves 'nublado', 'ensolarado', 'alto_consumo'
        mapeando para o índice em `dias`
    """
    ger_dia = [d["solar_kw"].sum() + d["eolico_kw"].sum() for d in dias]
    cons_dia = [(d["pivo_kw"] + d["captacao_kw"] + d["sede_kw"] + d["silo_kw"]).sum() for d in dias]
    razao = [cons_dia[i] / max(ger_dia[i], 0.1) for i in range(len(dias))]
    return {
        "nublado": int(np.argmin(ger_dia)),
        "ensolarado": int(np.argmax(ger_dia)),
        "alto_consumo": int(np.argmax(razao)),
    }


def classificar_dia(idx: int, dias: list[pd.DataFrame]) -> str:
    """Categoria de um dia usando quartis da geração e do consumo do mês.

    Enquanto `identificar_cenarios` devolve só os três dias extremos, esta
    função etiqueta qualquer dia — usada pelo servidor MCP para agrupar as
    métricas por cenário.

    Returns:
        'NUBLADO' | 'ENSOLARADO' | 'ALTO CONSUMO' | 'EQUILIBRADO'
    """
    ger_dia = np.array([d["solar_kw"].sum() + d["eolico_kw"].sum() for d in dias])
    cons_dia = np.array(
        [(d["pivo_kw"] + d["captacao_kw"] + d["sede_kw"] + d["silo_kw"]).sum() for d in dias]
    )
    g, c = ger_dia[idx], cons_dia[idx]
    q25_g, q75_g = np.quantile(ger_dia, [0.25, 0.75])
    q75_c = np.quantile(cons_dia, 0.75)
    if g <= q25_g:
        return "NUBLADO"
    if c >= q75_c and g >= q75_g:
        return "ALTO CONSUMO"
    if g >= q75_g:
        return "ENSOLARADO"
    return "EQUILIBRADO"


# ──────────────────────────────────────────────────────────────
# Harness de avaliação compartilhado
# ──────────────────────────────────────────────────────────────


def avaliar_politica(
    escolher,
    dias,
    tarifa_24h,
    *,
    cfg: dict = CONFIG,
    env_cls=None,
    n_dias: int = 30,
    tracker=None,
    tracker_key: str = "politica",
    propagar_soc: bool = True,
    soc_inicial: float | None = None,
) -> dict:
    """Roda uma política por `n_dias` e devolve as métricas médias diárias.

    Fonte única do laço de avaliação — IQL, heurístico e sem-agente usam este
    mesmo caminho, garantindo que as métricas sejam comparáveis (mesmo env,
    mesmos dias, mesma propagação de SOC).

    Args:
        escolher     : callable ``(env, est) -> (a_arm, a_cons, a_ger)``.
        env_cls      : classe do ambiente; None usa `FazendaEnergyEnv`.
        propagar_soc : se True, o SOC final de um dia inicia o dia seguinte.
        soc_inicial  : SOC do 1º dia; None usa `cfg['soc_inicial_pct']` (50%).
                       Permite continuar do SOC final do treino.
        tracker      : `mcp.tracker.MetricsTracker` opcional, alimentado passo
                       a passo e por episódio.
    """
    if env_cls is None:
        env_cls = FazendaEnergyEnv
    controlador = _ControladorFuncao(escolher)

    custos, redes, viols_soc, rewards = [], [], [], []
    soc_primeiro = cfg["soc_inicial_pct"] if soc_inicial is None else float(soc_inicial)
    soc_proximo = soc_primeiro
    soc_final = soc_primeiro

    for ep in range(n_dias):
        hist = simular_dia(
            controlador, dias[ep % len(dias)], tarifa_24h, cfg, soc_proximo, env_cls=env_cls
        )
        if tracker:
            for info in hist:
                tracker.registrar_passo(info, agente=tracker_key)
        custo_dia = sum(h["custo_r"] for h in hist)
        reward_dia = sum(h["reward"] for h in hist)
        soc_final = hist[-1]["soc"]
        if propagar_soc:
            soc_proximo = soc_final

        custos.append(custo_dia)
        redes.append(sum(h["rede_kwh"] for h in hist))
        viols_soc.append(sum(1 for h in hist if h["soc"] < cfg["soc_min_pct"]))
        rewards.append(reward_dia)

        if tracker:
            tracker.fechar_episodio(
                agente=tracker_key,
                reward_total=reward_dia,
                custo_total=custo_dia,
                epsilon=0.0,
                cenario="REAL",
            )

    return {
        "n_dias": n_dias,
        "soc_inicial_pct": float(soc_primeiro),
        "soc_final_pct": float(soc_final),
        "custo_medio_dia_rs": float(np.mean(custos)),
        "custo_std": float(np.std(custos)),
        "rede_media_dia_kwh": float(np.mean(redes)),
        "violacoes_soc_media_h_dia": float(np.mean(viols_soc)),
        "reward_medio_dia": float(np.mean(rewards)),
    }


class _ControladorFuncao:
    """Adapta uma função ``(env, est) -> ações`` ao contrato `Controlador`."""

    nome = "funcao"

    def __init__(self, escolher):
        self.decidir = escolher
