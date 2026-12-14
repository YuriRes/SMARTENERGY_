"""Fila de jobs própria e simples (plano da etapa 10, D5 e D14).

- Cada job tem uma pasta ``outputs/jobs/<job_id>/`` com ``job.json`` (estado) e
  ``saida.log`` (tudo o que o processo imprime).
- Um job por vez em cada máquina; os outros esperam ``na_fila``.
- O job roda num processo filho próprio (``python -m smarty_energy.servico.executor``),
  em outra sessão/grupo de processos: fechar o navegador ou derrubar o servidor do
  dashboard não interrompe o treino. Ao voltar, o servidor reencontra o job pelo PID.
- O executor grava ``codigo_saida.txt`` quando o comando termina; é assim que o
  servidor sabe se deu certo mesmo que não tenha sido ele a acompanhar o fim.
- Cancelar encerra o processo e todos os filhos.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
from datetime import datetime
from pathlib import Path

import psutil

from ..config import _ROOT, OUTPUT_DIR
from ..dados import FONTES
from ..divisoes import resolver
from .erros import Conflito, EntradaInvalida, NaoEncontrado
from .modelos import Job, ParametrosJob, TipoJob, TrechoLog

DIR_JOBS = OUTPUT_DIR / "jobs"
DIR_CONFIGS = _ROOT / "configs"
_JOB_ID = re.compile(r"^[0-9]{8}-[0-9]{6}-[0-9]{3}$")
_RUN_SALVO = re.compile(r"Run salvo em: .*[\\/]([A-Za-z0-9_.\-]+)\s*$", re.MULTILINE)
_RUN_SELECIONADO = re.compile(r"Run selecionado: ([A-Za-z0-9_.\-]+)")
_MAX_LOG = 200_000  # bytes devolvidos por leitura


def listar_configs() -> list[str]:
    """Arquivos .toml de ``configs/`` (os que podem ser usados num job)."""
    if not DIR_CONFIGS.is_dir():
        return []
    return sorted(p.name for p in DIR_CONFIGS.glob("*.toml"))


def montar_comando(tipo: TipoJob, p: ParametrosJob) -> list[str]:
    """Traduz o pedido num comando. Valida tudo o que vem da tela antes."""
    if tipo == "testes":
        return [sys.executable, "-m", "pytest", "tests", "-m", "not slow", "-q"]
    if tipo == "protocolo":
        if not p.script:
            raise EntradaInvalida(
                "Protocolo precisa do script (avaliar_controladores, braco_sa ou agregar)."
            )
        cmd = [sys.executable, f"scripts/protocolo/{p.script}.py"]
        if p.script == "braco_sa" and p.n_dias:
            cmd.append(str(p.n_dias))
        return cmd

    cmd = [sys.executable, "main.py", "--sem-dashboard"]
    if p.config:
        if p.config not in listar_configs():
            raise EntradaInvalida(f"Config '{p.config}' não existe em configs/.")
        cmd += ["--config", f"configs/{p.config}"]
    if p.fonte:
        if p.fonte not in FONTES:
            raise EntradaInvalida(f"Fonte '{p.fonte}' desconhecida ({', '.join(sorted(FONTES))}).")
        cmd += ["--fonte", p.fonte]
    if p.fazenda:
        cmd += ["--fazenda", p.fazenda]
    if p.divisao:
        try:
            divisao = resolver(p.divisao)
        except ValueError as e:
            raise EntradaInvalida(f"Divisão '{p.divisao}' desconhecida.") from e
        cmd += ["--divisao", divisao]
    if tipo == "treino":
        if p.seed is not None:
            cmd += ["--seed", str(p.seed)]
    elif tipo == "avaliacao":
        if not p.run_id:
            raise EntradaInvalida("Avaliação precisa de um run_id.")
        cmd += ["--run", p.run_id]
    return cmd


class FilaDeJobs:
    """Fila de jobs com estado em disco. Uma instância por servidor."""

    def __init__(self, diretorio: Path | None = None, cwd: Path | None = None):
        self.dir = diretorio or DIR_JOBS
        self.cwd = cwd or _ROOT
        self._trava = threading.RLock()
        self._parar = threading.Event()
        self._thread: threading.Thread | None = None

    # ── ciclo de vida ─────────────────────────────────────────────

    def iniciar(self, intervalo_s: float = 1.0) -> None:
        """Começa a vigiar a fila numa thread (chamado ao subir o servidor)."""
        if self._thread and self._thread.is_alive():
            return
        self._parar.clear()

        def laco():
            while not self._parar.wait(intervalo_s):
                try:
                    self.passo()
                except Exception as e:  # noqa: BLE001 - a fila não pode morrer por um job
                    print(f"[jobs] erro na fila: {e}", file=sys.stderr)

        self._thread = threading.Thread(target=laco, name="fila-de-jobs", daemon=True)
        self._thread.start()

    def parar(self) -> None:
        self._parar.set()

    # ── operações ─────────────────────────────────────────────────

    def criar(self, tipo: TipoJob, parametros: ParametrosJob) -> Job:
        comando = montar_comando(tipo, parametros)
        with self._trava:
            agora = datetime.now()
            job_id = agora.strftime("%Y%m%d-%H%M%S-") + f"{agora.microsecond // 1000:03d}"
            while (self.dir / job_id).exists():
                agora = datetime.now()
                job_id = agora.strftime("%Y%m%d-%H%M%S-") + f"{agora.microsecond // 1000:03d}"
            job = Job(
                job_id=job_id,
                tipo=tipo,
                parametros=parametros,
                estado="na_fila",
                comando=comando,
                criado_em=agora.isoformat(timespec="seconds"),
            )
            (self.dir / job_id).mkdir(parents=True)
            self._gravar(job)
        self.passo()
        return self.ler(job_id)

    def listar(self) -> list[Job]:
        if not self.dir.is_dir():
            return []
        jobs = []
        for pasta in self.dir.iterdir():
            if (pasta / "job.json").exists():
                try:
                    jobs.append(self._ler_arquivo(pasta.name))
                except (ValueError, OSError):
                    continue
        return sorted(jobs, key=lambda j: j.job_id, reverse=True)

    def ler(self, job_id: str) -> Job:
        return self._ler_arquivo(self._validar(job_id))

    def log(self, job_id: str, desde: int = 0) -> TrechoLog:
        job = self.ler(job_id)
        arq = self.dir / job_id / "saida.log"
        if not arq.exists():
            return TrechoLog(job=job, texto="", proximo=0)
        with open(arq, "rb") as f:
            f.seek(desde)
            bruto = f.read(_MAX_LOG)
        return TrechoLog(
            job=job, texto=bruto.decode("utf-8", errors="replace"), proximo=desde + len(bruto)
        )

    def cancelar(self, job_id: str) -> Job:
        with self._trava:
            job = self.ler(job_id)
            if job.estado == "na_fila":
                job.estado = "cancelado"
                job.terminado_em = _agora()
            elif job.estado == "rodando":
                if job.pid:
                    _encerrar_arvore(job.pid)
                job.estado = "cancelado"
                job.terminado_em = _agora()
            else:
                raise Conflito(f"Job {job_id} já terminou ({job.estado}).")
            self._gravar(job)
            return job

    # ── laço da fila ──────────────────────────────────────────────

    def passo(self) -> None:
        """Atualiza o job que está rodando e, se a máquina estiver livre, inicia o próximo."""
        with self._trava:
            jobs = self.listar()
            rodando = [j for j in jobs if j.estado == "rodando"]
            for job in rodando:
                self._atualizar_rodando(job)
            if any(j.estado == "rodando" for j in (self.ler(j.job_id) for j in rodando)):
                return
            fila = sorted((j for j in jobs if j.estado == "na_fila"), key=lambda j: j.job_id)
            if fila:
                self._disparar(fila[0])

    def _atualizar_rodando(self, job: Job) -> None:
        pasta = self.dir / job.job_id
        codigo = pasta / "codigo_saida.txt"
        vivo = job.pid is not None and _processo_vivo(job.pid)
        if codigo.exists():
            try:
                job.codigo_saida = int(codigo.read_text(encoding="utf-8").strip())
            except ValueError:
                job.codigo_saida = -1
            job.estado = "concluido" if job.codigo_saida == 0 else "falhou"
        elif not vivo:
            job.estado = "interrompido"
            job.erro = "O processo do job sumiu sem gravar o código de saída."
        else:
            return
        job.terminado_em = _agora()
        job.run_id = job.run_id or _run_do_log(pasta / "saida.log")
        self._gravar(job)

    def _disparar(self, job: Job) -> None:
        pasta = self.dir / job.job_id
        cmd = [
            sys.executable,
            "-m",
            "smarty_energy.servico.executor",
            str(pasta),
            "--",
            *job.comando,
        ]
        env = {
            **os.environ,
            "PYTHONUNBUFFERED": "1",
            "PYTHONIOENCODING": "utf-8",
            "PYTHONPATH": os.pathsep.join(
                [str(self.cwd / "src"), *filter(None, [os.environ.get("PYTHONPATH")])]
            ),
        }
        extra: dict = {}
        if os.name == "nt":
            extra["creationflags"] = (
                subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
            )
        else:
            extra["start_new_session"] = True
        try:
            proc = subprocess.Popen(
                cmd,
                cwd=self.cwd,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                **extra,
            )
        except OSError as e:
            job.estado = "falhou"
            job.erro = f"Não foi possível iniciar: {e}"
            job.terminado_em = _agora()
            self._gravar(job)
            return
        job.estado = "rodando"
        job.pid = proc.pid
        job.iniciado_em = _agora()
        self._gravar(job)

    # ── disco ─────────────────────────────────────────────────────

    def _validar(self, job_id: str) -> str:
        if not _JOB_ID.match(job_id or ""):
            raise EntradaInvalida(f"job_id inválido: {job_id!r}")
        if not (self.dir / job_id / "job.json").exists():
            raise NaoEncontrado(f"Job '{job_id}' não encontrado")
        return job_id

    def _ler_arquivo(self, job_id: str) -> Job:
        texto = (self.dir / job_id / "job.json").read_text(encoding="utf-8")
        return Job.model_validate_json(texto)

    def _gravar(self, job: Job) -> None:
        destino = self.dir / job.job_id / "job.json"
        tmp = destino.with_suffix(".tmp")
        tmp.write_text(json.dumps(job.model_dump(), ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, destino)


def _agora() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _processo_vivo(pid: int) -> bool:
    try:
        proc = psutil.Process(pid)
        return proc.is_running() and proc.status() != psutil.STATUS_ZOMBIE
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return False


def _encerrar_arvore(pid: int) -> None:
    try:
        pai = psutil.Process(pid)
    except psutil.NoSuchProcess:
        return
    processos = [*pai.children(recursive=True), pai]
    for p in processos:
        try:
            p.terminate()
        except psutil.NoSuchProcess:
            pass
    _, vivos = psutil.wait_procs(processos, timeout=5)
    for p in vivos:
        try:
            p.kill()
        except psutil.NoSuchProcess:
            pass


def _run_do_log(arq: Path) -> str | None:
    if not arq.exists():
        return None
    texto = arq.read_text(encoding="utf-8", errors="replace")
    m = _RUN_SALVO.search(texto) or _RUN_SELECIONADO.search(texto)
    return m.group(1) if m else None
