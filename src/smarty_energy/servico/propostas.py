"""Propostas de mudança (plano da etapa 10, D7): nada é aplicado em silêncio.

Uma proposta é de **config** (parâmetros sobre uma config base, gravada em ``configs/``
ao aprovar) ou de **código** (diff unificado; ao aprovar vira o branch local
``proposta/<id>`` sem mexer na pasta de trabalho, para revisar e abrir PR).
Ficam em ``outputs/propostas/<id>/proposta.json``.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import uuid
from datetime import datetime
from pathlib import Path

from ..config import _ROOT, Config
from . import configuracoes
from .erros import Conflito, EntradaInvalida, NaoEncontrado
from .modelos import EntradaProposta, Proposta

DIR_PROPOSTAS = _ROOT / "outputs" / "propostas"
_ID = re.compile(r"^[0-9]{8}-[0-9]{6}-[0-9a-f]{6}$")


def _git(*args: str, entrada: str | None = None, env: dict | None = None, cwd: Path = _ROOT) -> str:
    r = subprocess.run(
        ["git", *args],
        cwd=cwd,
        input=entrada,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, **(env or {})},
    )
    if r.returncode != 0:
        raise EntradaInvalida(f"git {args[0]}: {(r.stderr or r.stdout).strip()}")
    return r.stdout.strip()


def _diff(texto: str) -> str:
    return texto if texto.endswith("\n") else texto + "\n"


class Propostas:
    def __init__(self, diretorio: Path | None = None, repo: Path = _ROOT):
        self.dir = diretorio or DIR_PROPOSTAS
        self.repo = repo

    def criar(self, entrada: EntradaProposta, origem: str = "") -> Proposta:
        if entrada.tipo == "config":
            if not entrada.valores:
                raise EntradaInvalida("Proposta de config precisa de 'valores'.")
            try:
                Config.de_dict(entrada.valores)
            except ValueError as e:
                raise EntradaInvalida(str(e)) from e
            if entrada.config_base:
                configuracoes.ler(entrada.config_base)  # existe?
            configuracoes._caminho(entrada.config_nome or "")  # nome válido?
        else:
            if not entrada.diff:
                raise EntradaInvalida("Proposta de código precisa de 'diff' (diff unificado).")
            _git("apply", "--check", "-", entrada=_diff(entrada.diff), cwd=self.repo)

        agora = datetime.now()
        p = Proposta(
            **entrada.model_dump(),
            id=f"{agora:%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:6]}",
            criada_em=agora.isoformat(timespec="seconds"),
            estado="pendente",
            origem=origem,
        )
        self._gravar(p)
        return p

    def listar(self) -> list[Proposta]:
        if not self.dir.exists():
            return []
        props = [
            Proposta.model_validate_json(a.read_text(encoding="utf-8"))
            for a in self.dir.glob("*/proposta.json")
        ]
        return sorted(props, key=lambda p: p.id, reverse=True)

    def ler(self, proposta_id: str) -> Proposta:
        arquivo = self._arquivo(proposta_id)
        if not arquivo.exists():
            raise NaoEncontrado(f"Proposta {proposta_id} não existe.")
        return Proposta.model_validate_json(arquivo.read_text(encoding="utf-8"))

    def aprovar(self, proposta_id: str) -> Proposta:
        p = self._pendente(proposta_id)
        if p.tipo == "config":
            base = configuracoes.ler(p.config_base) if p.config_base else {}
            valores = {**base.get("valores", {}), **(p.valores or {})}
            dados = {**base.get("dados", {}), **(p.dados or {})}
            arq = configuracoes.salvar(
                p.config_nome or "", valores, dados, f"Proposta {p.id}: {p.titulo}"
            )
            p.resultado = f"configs/{arq['nome']}.toml"
        else:
            p.resultado = self._branch(p)
        p.estado = "aprovada"
        self._gravar(p)
        return p

    def rejeitar(self, proposta_id: str, motivo: str) -> Proposta:
        p = self._pendente(proposta_id)
        p.estado, p.resultado = "rejeitada", motivo
        self._gravar(p)
        return p

    def _branch(self, p: Proposta) -> str:
        """Commit do diff sobre HEAD num índice temporário: a pasta de trabalho fica intacta."""
        nome = f"proposta/{p.id}"
        with tempfile.TemporaryDirectory() as tmp:
            env = {"GIT_INDEX_FILE": str(Path(tmp) / "index")}
            _git("read-tree", "HEAD", env=env, cwd=self.repo)
            _git("apply", "--cached", "-", entrada=_diff(p.diff or ""), env=env, cwd=self.repo)
            arvore = _git("write-tree", env=env, cwd=self.repo)
        msg = f"{p.titulo}\n\n{p.justificativa}\n\nProposta {p.id} aprovada no dashboard."
        commit = _git("commit-tree", arvore, "-p", "HEAD", "-m", msg, cwd=self.repo)
        _git("update-ref", f"refs/heads/{nome}", commit, cwd=self.repo)
        return nome

    def _pendente(self, proposta_id: str) -> Proposta:
        p = self.ler(proposta_id)
        if p.estado != "pendente":
            raise Conflito(f"Proposta {proposta_id} já está {p.estado}.")
        return p

    def _arquivo(self, proposta_id: str) -> Path:
        if not _ID.match(proposta_id):
            raise EntradaInvalida(f"Id de proposta inválido: {proposta_id!r}")
        return self.dir / proposta_id / "proposta.json"

    def _gravar(self, p: Proposta) -> None:
        arquivo = self._arquivo(p.id)
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(
            json.dumps(p.model_dump(), ensure_ascii=False, indent=2), encoding="utf-8"
        )
