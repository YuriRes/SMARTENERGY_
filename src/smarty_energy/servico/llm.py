"""Sessões de LLM no dashboard (plano da etapa 10, tela 8): chat e LLM revisora.

A LLM usa como ferramentas as mesmas operações do registro (as de leitura, as de job,
``esperar_job`` e ``criar_proposta``), chamadas dentro do processo. Ela **não** grava
config nem código: toda mudança vira proposta, que uma pessoa aprova na tela (D7).

Cada sessão roda numa thread do servidor (não na fila de jobs, para poder disparar e
esperar jobs) e fica em ``outputs/llm/<id>/``: ``sessao.json`` (metadados e histórico no
formato do provedor) e ``eventos.jsonl`` (o que a tela mostra).

Provedores (D11), com chaves no ``.env``: qualquer endpoint compatível com a OpenAI
(ex.: vLLM da Spark), OpenAI, Anthropic e Gemini (pelo endpoint compatível do Google).
"""

from __future__ import annotations

import contextvars
import json
import os
import re
import threading
import uuid
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from ..config import _ROOT
from .erros import Conflito, EntradaInvalida, NaoEncontrado
from .modelos import EventoLLM, SessaoLLM

DIR_LLM = _ROOT / "outputs" / "llm"
MAX_RODADAS = 40
MAX_RESULTADO = 12_000
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
_ID = re.compile(r"^[0-9]{8}-[0-9]{6}-[0-9a-f]{6}$")
# Sessão que está chamando a ferramenta (vira a "origem" de uma proposta).
SESSAO_ATUAL: contextvars.ContextVar[str] = contextvars.ContextVar("sessao_llm", default="")

OBJETIVO_REVISORA = (
    "Revise a bancada: veja os runs mais recentes (avaliação, curva e rastreio), "
    "identifique o ponto mais fraco do RL frente às regras e proponha UMA mudança de "
    "configuração (ou de código, se não couber em config) com justificativa baseada nos números. "
    "Se precisar de evidência nova, rode um treino curto com a config rapido.toml e espere terminar."
)

_BASE = """\
Você trabalha na bancada SmartEnergy: um simulador de fazenda irrigada (solar, eólica, \
bateria, cargas, tarifa Azul, limite de conexão) onde se comparam controladores (RL \
multiagente IQL, regras, SA, LLM) sob a mesma física e os mesmos dados. Responda em \
português. Use as ferramentas para tudo o que for número: nunca invente resultado.

Regras da bancada: resultado sem config, dados, seed e commit não existe; o checkpoint \
é escolhido na validação e o teste só entra na avaliação final; não cite números de dias \
usados para treinar como desempenho.
"""

_REVISORA = """
Você é a LLM revisora do ambiente. Você não altera nada diretamente: toda mudança vira \
proposta (`criar_proposta`), que uma pessoa aprova ou rejeita.
- Mudança de parâmetro (física, limites, metas, recompensa, hiperparâmetros do IQL): \
proposta tipo "config" com `config_base` (ex.: "rapido"), `config_nome` novo e só os \
`valores` que mudam (nomes de `esquema_config`).
- Lógica que não cabe em config: proposta tipo "codigo" com um diff unificado contra o \
repositório (caminhos relativos à raiz, com prefixos a/ e b/).
Para gerar evidência, ponha jobs na fila (`criar_job`, `criar_lote`) e use `esperar_job`. \
Termine com um resumo curto: o que viu, o que propôs e por quê.
"""


def _agora() -> str:
    return datetime.now().isoformat(timespec="seconds")


def provedores() -> list[dict]:
    """Provedores e se estão configurados no .env."""
    compat_url = os.getenv("LLM_BASE_URL") or os.getenv("JUDGE_BASE_URL") or ""
    return [
        {
            "nome": "openai-compativel",
            "disponivel": bool(compat_url),
            "modelo_padrao": os.getenv("LLM_MODEL") or os.getenv("JUDGE_MODEL") or "",
            "como_configurar": "LLM_BASE_URL (ex.: http://localhost:8001/v1), LLM_MODEL e, se houver, LLM_API_KEY",
        },
        {
            "nome": "openai",
            "disponivel": bool(os.getenv("OPENAI_API_KEY")),
            "modelo_padrao": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            "como_configurar": "OPENAI_API_KEY (e OPENAI_MODEL, opcional)",
        },
        {
            "nome": "anthropic",
            "disponivel": bool(os.getenv("ANTHROPIC_API_KEY")),
            "modelo_padrao": os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"),
            "como_configurar": "ANTHROPIC_API_KEY (e ANTHROPIC_MODEL, opcional)",
        },
        {
            "nome": "gemini",
            "disponivel": bool(os.getenv("GEMINI_API_KEY")),
            "modelo_padrao": os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            "como_configurar": "GEMINI_API_KEY (e GEMINI_MODEL, opcional)",
        },
    ]


# ── Ferramentas ─────────────────────────────────────────────────


def _sem_refs(esquema: dict) -> dict:
    """Esquema JSON sem $ref/$defs (alguns provedores não aceitam referências)."""
    defs = esquema.pop("$defs", {})

    def resolver(no):
        if isinstance(no, dict):
            if "$ref" in no:
                return resolver(dict(defs[no["$ref"].split("/")[-1]]))
            return {k: resolver(v) for k, v in no.items() if k != "title"}
        if isinstance(no, list):
            return [resolver(v) for v in no]
        return no

    return resolver(esquema)


def ferramentas(registro: dict, permitidas: Callable) -> list[dict]:
    """Ferramentas em formato neutro: nome, descrição e esquema da entrada."""
    saida = []
    for op in registro.values():
        if not permitidas(op):
            continue
        esquema = (
            _sem_refs(op.entrada.model_json_schema())
            if op.entrada
            else {"type": "object", "properties": {}}
        )
        saida.append({"nome": op.nome, "descricao": op.descricao or op.nome, "esquema": esquema})
    return saida


def executar_ferramenta(registro: dict, nome: str, argumentos: dict) -> str:
    op = registro.get(nome)
    if op is None:
        return f"Erro: ferramenta desconhecida {nome!r}."
    try:
        resultado = op.funcao(op.entrada(**argumentos)) if op.entrada else op.funcao()
        texto = resultado.model_dump_json()
    except Exception as e:  # o erro volta para a LLM corrigir a chamada
        return f"Erro: {e}"
    if len(texto) > MAX_RESULTADO:
        texto = texto[:MAX_RESULTADO] + f"... [cortado: {len(texto)} caracteres]"
    return texto


# ── Clientes por provedor ───────────────────────────────────────


class _ClienteOpenAI:
    """Chat Completions com tools: OpenAI, vLLM e Gemini (endpoint compatível)."""

    def __init__(self, provedor: str, modelo: str):
        from openai import OpenAI

        if provedor == "openai-compativel":
            url = os.getenv("LLM_BASE_URL") or os.getenv("JUDGE_BASE_URL")
            chave = os.getenv("LLM_API_KEY") or os.getenv("JUDGE_API_KEY") or "EMPTY"
            self.cliente = OpenAI(base_url=url, api_key=chave)
        elif provedor == "gemini":
            self.cliente = OpenAI(base_url=GEMINI_URL, api_key=os.getenv("GEMINI_API_KEY"))
        else:
            self.cliente = OpenAI()
        self.modelo = modelo

    def mensagem_usuario(self, texto: str) -> dict:
        return {"role": "user", "content": texto}

    def passo(self, sistema: str, historico: list, tools: list[dict]):
        """Uma chamada. Devolve (texto, [(id, nome, args)], mensagens a anexar ao histórico)."""
        r = self.cliente.chat.completions.create(
            model=self.modelo,
            messages=[{"role": "system", "content": sistema}, *historico],
            tools=[
                {
                    "type": "function",
                    "function": {
                        "name": t["nome"],
                        "description": t["descricao"],
                        "parameters": t["esquema"],
                    },
                }
                for t in tools
            ],
        )
        m = r.choices[0].message
        chamadas = [
            (c.id, c.function.name, json.loads(c.function.arguments or "{}"))
            for c in (m.tool_calls or [])
        ]
        msg = {"role": "assistant", "content": m.content or ""}
        if m.tool_calls:
            msg["tool_calls"] = [c.model_dump() for c in m.tool_calls]
        return m.content or "", chamadas, [msg]

    def respostas(self, resultados: list[tuple[str, str]]) -> list[dict]:
        return [{"role": "tool", "tool_call_id": i, "content": t} for i, t in resultados]


class _ClienteAnthropic:
    def __init__(self, modelo: str):
        import anthropic

        self.cliente = anthropic.Anthropic()
        self.modelo = modelo

    def mensagem_usuario(self, texto: str) -> dict:
        return {"role": "user", "content": texto}

    def passo(self, sistema: str, historico: list, tools: list[dict]):
        r = self.cliente.messages.create(
            model=self.modelo,
            max_tokens=8000,
            system=sistema,
            messages=historico,
            tools=[
                {"name": t["nome"], "description": t["descricao"], "input_schema": t["esquema"]}
                for t in tools
            ],
        )
        blocos = [b.model_dump(exclude_none=True) for b in r.content]
        texto = "\n".join(b["text"] for b in blocos if b["type"] == "text")
        chamadas = [(b["id"], b["name"], b["input"]) for b in blocos if b["type"] == "tool_use"]
        return texto, chamadas, [{"role": "assistant", "content": blocos}]

    def respostas(self, resultados: list[tuple[str, str]]) -> list[dict]:
        if not resultados:
            return []
        return [
            {
                "role": "user",
                "content": [
                    {"type": "tool_result", "tool_use_id": i, "content": t} for i, t in resultados
                ],
            }
        ]


def _cliente(provedor: str, modelo: str):
    if provedor == "anthropic":
        return _ClienteAnthropic(modelo)
    return _ClienteOpenAI(provedor, modelo)


# ── Sessões ─────────────────────────────────────────────────────


class SessoesLLM:
    """Sessões gravadas em disco; cada rodada de conversa roda numa thread."""

    def __init__(self, registro: dict, permitidas: Callable, diretorio: Path | None = None):
        self.registro = registro
        self.permitidas = permitidas
        self.dir = diretorio or DIR_LLM
        self._threads: dict[str, threading.Thread] = {}
        self._parar: set[str] = set()
        self._trava = threading.Lock()
        self.fabrica_cliente = _cliente  # trocável nos testes

    def iniciar(self, provedor: str, modelo: str | None, modo: str, mensagem: str) -> SessaoLLM:
        info = next(p for p in provedores() if p["nome"] == provedor)
        if not info["disponivel"]:
            raise EntradaInvalida(
                f"Provedor {provedor} não configurado: {info['como_configurar']}."
            )
        modelo = modelo or info["modelo_padrao"]
        if not modelo:
            raise EntradaInvalida("Informe o modelo.")
        agora = datetime.now()
        sessao = SessaoLLM(
            id=f"{agora:%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:6]}",
            provedor=provedor,
            modelo=modelo,
            modo=modo,
            criada_em=agora.isoformat(timespec="seconds"),
            estado="aguardando",
            titulo=mensagem.strip().splitlines()[0][:80],
        )
        self._gravar(sessao, [])
        return self.enviar(sessao.id, mensagem)

    def enviar(self, sessao_id: str, mensagem: str) -> SessaoLLM:
        with self._trava:
            sessao, historico = self._ler(sessao_id)
            if sessao.estado == "rodando":
                raise Conflito("A LLM ainda está respondendo.")
            sessao.estado = "rodando"
            self._gravar(sessao, historico)
            self._parar.discard(sessao_id)
            t = threading.Thread(
                target=self._rodar, args=(sessao_id, mensagem), daemon=True, name=f"llm-{sessao_id}"
            )
            self._threads[sessao_id] = t
            t.start()
        return sessao

    def parar(self, sessao_id: str) -> SessaoLLM:
        sessao, _ = self._ler(sessao_id)
        self._parar.add(sessao_id)
        return sessao

    def listar(self) -> list[SessaoLLM]:
        if not self.dir.exists():
            return []
        sessoes = [self._ler(p.parent.name)[0] for p in self.dir.glob("*/sessao.json")]
        return sorted(sessoes, key=lambda s: s.id, reverse=True)

    def eventos(self, sessao_id: str, desde: int = 0) -> tuple[SessaoLLM, list[EventoLLM]]:
        sessao, _ = self._ler(sessao_id)
        arquivo = self._pasta(sessao_id) / "eventos.jsonl"
        linhas = arquivo.read_text(encoding="utf-8").splitlines() if arquivo.exists() else []
        return sessao, [EventoLLM.model_validate_json(x) for x in linhas[desde:]]

    def esperar(self, sessao_id: str, timeout_s: float = 30) -> None:
        """Espera a rodada em andamento terminar (testes)."""
        t = self._threads.get(sessao_id)
        if t:
            t.join(timeout_s)

    # ── laço ──

    def _rodar(self, sessao_id: str, mensagem: str) -> None:
        sessao, historico = self._ler(sessao_id)
        SESSAO_ATUAL.set(sessao_id)
        self._evento(sessao_id, "usuario", mensagem)
        estado = "aguardando"
        try:
            cliente = self.fabrica_cliente(sessao.provedor, sessao.modelo)
            sistema = _BASE + (_REVISORA if sessao.modo == "revisora" else "")
            tools = ferramentas(self.registro, self.permitidas)
            historico.append(cliente.mensagem_usuario(mensagem))
            for _ in range(MAX_RODADAS):
                if sessao_id in self._parar:
                    estado = "parada"
                    self._evento(sessao_id, "fim", "Parada pelo usuário.")
                    break
                texto, chamadas, novas = cliente.passo(sistema, historico, tools)
                historico += novas
                if texto.strip():
                    self._evento(sessao_id, "assistente", texto)
                if not chamadas:
                    break
                resultados = []
                for cid, nome, args in chamadas:
                    self._evento(
                        sessao_id, "ferramenta", json.dumps(args, ensure_ascii=False), nome
                    )
                    saida = executar_ferramenta(self.registro, nome, args)
                    self._evento(sessao_id, "resultado", saida, nome)
                    resultados.append((cid, saida))
                historico += cliente.respostas(resultados)
                self._gravar(sessao, historico)
            else:
                self._evento(sessao_id, "fim", f"Limite de {MAX_RODADAS} rodadas atingido.")
        except Exception as e:
            estado = "erro"
            self._evento(sessao_id, "erro", f"{type(e).__name__}: {e}")
        sessao.estado = estado
        self._gravar(sessao, historico)

    # ── arquivos ──

    def _pasta(self, sessao_id: str) -> Path:
        if not _ID.match(sessao_id):
            raise EntradaInvalida(f"Id de sessão inválido: {sessao_id!r}")
        return self.dir / sessao_id

    def _ler(self, sessao_id: str) -> tuple[SessaoLLM, list]:
        arquivo = self._pasta(sessao_id) / "sessao.json"
        if not arquivo.exists():
            raise NaoEncontrado(f"Sessão {sessao_id} não existe.")
        bruto = json.loads(arquivo.read_text(encoding="utf-8"))
        sessao = SessaoLLM(**bruto["sessao"])
        if sessao.estado == "rodando" and sessao_id not in self._threads:
            sessao.estado = "aguardando"  # o servidor reiniciou no meio da rodada
        return sessao, bruto["historico"]

    def _gravar(self, sessao: SessaoLLM, historico: list) -> None:
        pasta = self._pasta(sessao.id)
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "sessao.json").write_text(
            json.dumps({"sessao": sessao.model_dump(), "historico": historico}, ensure_ascii=False),
            encoding="utf-8",
        )

    def _evento(self, sessao_id: str, tipo: str, texto: str, nome: str = "") -> None:
        ev = EventoLLM(tipo=tipo, texto=texto, nome=nome, hora=_agora())
        with open(self._pasta(sessao_id) / "eventos.jsonl", "a", encoding="utf-8") as f:
            f.write(ev.model_dump_json() + "\n")
