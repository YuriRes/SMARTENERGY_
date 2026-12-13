"""Camada de serviço do dashboard (etapa 10, fase 10.1): runs, fila de jobs e API."""

import json
import sys
import time

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from smarty_energy.api.app import criar_app
from smarty_energy.servico import jobs as mod_jobs
from smarty_energy.servico import operacoes
from smarty_energy.servico.erros import EntradaInvalida, NaoEncontrado
from smarty_energy.servico.jobs import FilaDeJobs, montar_comando
from smarty_energy.servico.modelos import ParametrosJob
from smarty_energy.servico.repositorio_runs import RepositorioDeRuns


def _criar_run(base, run_id, *, avaliacao=True, n=50):
    pasta = base / run_id
    pasta.mkdir(parents=True)
    (pasta / "meta.json").write_text(
        json.dumps(
            {
                "run_id": run_id,
                "criado_em": "2026-12-13T10:00:00",
                "n_episodios": n,
                "label": "",
                "favorito": False,
                "rastreio": {"seed": 7, "citavel": False, "git": {"commit": "abc", "sujo": True}},
            }
        ),
        encoding="utf-8",
    )
    pd.DataFrame(
        {
            "episodio": range(1, n + 1),
            "rewards": [-float(i) for i in range(n)],
            "custos": [100.0 - i for i in range(n)],
            "epsilons": [1.0] * n,
        }
    ).to_csv(pasta / "metricas_episodios.csv", index=False)
    if avaliacao:
        ctrl = {
            "custo_r_dia": 90.0,
            "rede_kwh_dia": 1.0,
            "violacoes_soc_dia": 0.0,
            "reward_dia": -1.0,
        }
        (pasta / "avaliacao.json").write_text(
            json.dumps({"periodo": "jan", "controladores": {"rl": ctrl, "heuristico": ctrl}}),
            encoding="utf-8",
        )
    return pasta


@pytest.fixture
def repo(tmp_path):
    local, arquivado = tmp_path / "local", tmp_path / "arquivado"
    _criar_run(local, "2026-12-13_100000")
    _criar_run(arquivado, "2026-01-01_000000", avaliacao=False, n=2000)
    return RepositorioDeRuns(local, arquivado)


# ── RepositorioDeRuns ─────────────────────────────────────────


def test_lista_as_duas_fontes_e_diz_a_origem(repo):
    runs = repo.listar()
    assert [(r.run_id, r.origem) for r in runs] == [
        ("2026-12-13_100000", "local"),
        ("2026-01-01_000000", "arquivado"),
    ]
    assert runs[0].avaliacao["rl"].custo_r_dia == 90.0
    assert runs[0].seed == 7 and runs[0].sujo is True
    assert runs[1].avaliacao is None


def test_curva_reduzida_preserva_a_media(repo):
    curva = repo.ler("2026-01-01_000000").curva
    assert curva.n_episodios == 2000
    assert len(curva.episodio) <= 600
    assert sum(curva.custo) / len(curva.custo) == pytest.approx(100.0 - 999.5, abs=1.0)


def test_atualizar_so_runs_locais(repo):
    r = repo.atualizar("2026-12-13_100000", rotulo=" teste ", favorito=True)
    assert (r.rotulo, r.favorito) == ("teste", True)
    with pytest.raises(EntradaInvalida):
        repo.atualizar("2026-01-01_000000", rotulo="x")


def test_run_id_invalido_ou_inexistente(repo):
    with pytest.raises(EntradaInvalida):
        repo.ler("../fora")
    with pytest.raises(NaoEncontrado):
        repo.ler("nao_existe")


# ── Fila de jobs ──────────────────────────────────────────────


def test_comando_valida_o_que_vem_da_tela():
    cmd = montar_comando("treino", ParametrosJob(config="rapido.toml", seed=3))
    assert cmd[1:] == [
        "main.py",
        "--sem-dashboard",
        "--config",
        "configs/rapido.toml",
        "--seed",
        "3",
    ]
    with pytest.raises(EntradaInvalida):
        montar_comando("treino", ParametrosJob(config="../segredo.toml"))
    with pytest.raises(EntradaInvalida):
        montar_comando("treino", ParametrosJob(fonte="inexistente"))
    with pytest.raises(EntradaInvalida):
        montar_comando("avaliacao", ParametrosJob())


def _esperar(fila, job_id, estados, limite=30):
    fim = time.time() + limite
    while time.time() < fim:
        fila.passo()
        job = fila.ler(job_id)
        if job.estado in estados:
            return job
        time.sleep(0.2)
    raise AssertionError(f"job {job_id} ficou em {fila.ler(job_id).estado}")


@pytest.fixture
def fila(tmp_path, monkeypatch):
    """Fila com comandos de mentira (python -c), sem treinar nada."""
    scripts = {
        "treino": "print('Run salvo em: outputs/runs/2026-12-13_120000')",
        "testes": "import time; time.sleep(60)",
        "avaliacao": "import sys; sys.exit(3)",
    }
    monkeypatch.setattr(
        mod_jobs, "montar_comando", lambda tipo, p: [sys.executable, "-c", scripts[tipo]]
    )
    from pathlib import Path

    return FilaDeJobs(tmp_path / "jobs", cwd=Path(__file__).resolve().parents[1])


def test_job_concluido_grava_log_e_run(fila):
    job = fila.criar("treino", ParametrosJob())
    job = _esperar(fila, job.job_id, {"concluido", "falhou"})
    assert job.estado == "concluido" and job.codigo_saida == 0
    assert job.run_id == "2026-12-13_120000"
    assert "Run salvo em" in fila.log(job.job_id).texto


def test_job_que_falha_e_fila_um_por_vez(fila):
    lento = fila.criar("testes", ParametrosJob())
    falho = fila.criar("avaliacao", ParametrosJob())
    assert fila.ler(lento.job_id).estado == "rodando"
    assert fila.ler(falho.job_id).estado == "na_fila"
    cancelado = fila.cancelar(lento.job_id)
    assert cancelado.estado == "cancelado"
    job = _esperar(fila, falho.job_id, {"concluido", "falhou"})
    assert (job.estado, job.codigo_saida) == ("falhou", 3)


# ── API (mesmas operações no HTTP e no MCP) ───────────────────


def test_api_expoe_todas_as_operacoes(repo, monkeypatch):
    monkeypatch.setattr(operacoes, "repositorio", repo)
    with TestClient(criar_app(com_fila=False)) as c:
        caminhos = c.get("/openapi.json").json()["paths"]
        for nome in operacoes.REGISTRO:
            assert f"/api/op/{nome}" in caminhos
        assert c.post("/api/op/listar_runs").json()["runs"][0]["run_id"] == "2026-12-13_100000"
        r = c.post("/api/op/ler_run", json={"run_id": "nao_existe"})
        assert r.status_code == 404 and "não encontrado" in r.json()["detail"]


# ── Análises, exportação e arquivo (fase 10.1) ────────────────


def _trace(pasta, n_dias=2):
    linhas = []
    for ctrl in ("heuristico", "rl"):
        for d in range(n_dias):
            for h in range(24):
                linhas.append(
                    {
                        "controlador": ctrl,
                        "dia": d,
                        "data": f"2025-01-0{d + 1}",
                        "hora": h,
                        **{c: 1.0 for c in operacoes.analise.COLUNAS_DIA if c != "hora"},
                        "custo_r": 2.0 if ctrl == "heuristico" else 1.0,
                        "pivo_kw_consumido": 8.0 if 5 <= h < 13 else 0.0,
                        "pivo_kw_nominal": 8.0,
                    }
                )
    pd.DataFrame(linhas).to_csv(pasta / "trace_avaliacao.csv.gz", index=False)


def test_dia_e_maquina_saem_do_trace(repo):
    _, pasta = repo.pasta("2026-12-13_100000")
    _trace(pasta)
    trace = operacoes.analise.ler_trace(pasta)
    dias = operacoes.analise.resumo_dias(trace)
    assert dias[0]["custos"] == {"heuristico": 48.0, "rl": 24.0}
    dia = operacoes.analise.dia(trace, 1)
    assert len(dia["controladores"]["rl"]["custo_r"]) == 24
    maq = operacoes.analise.maquina(trace, "Pivô (irrigação)")
    assert maq["consumo_diario"]["rl"] == [64.0, 64.0]
    with pytest.raises(EntradaInvalida):
        operacoes.analise.dia(trace, 9)


def test_run_sem_trace_avisa(repo):
    _, pasta = repo.pasta("2026-12-13_100000")
    with pytest.raises(NaoEncontrado, match="Avalie de novo"):
        operacoes.analise.ler_trace(pasta)


def test_exportar_gera_figuras_tabelas_e_origem(repo):
    _, pasta = repo.pasta("2026-12-13_100000")
    _trace(pasta)
    gerados = operacoes.exportar.exportar(pasta)
    for nome in (
        "origem.json",
        "curva_aprendizado.pdf",
        "tabela_controladores.tex",
        "custo_diario.png",
    ):
        assert nome in gerados and (pasta / "exportado" / nome).exists()
    assert json.loads((pasta / "exportado" / "origem.json").read_text())["seed"] == 7


def test_arquivar_copia_so_o_leve(repo):
    import pickle

    import numpy as np

    _, pasta = repo.pasta("2026-12-13_100000")
    with open(pasta / "qtable_gerente.pkl", "wb") as f:
        pickle.dump({"q_table": {(0, 1): np.array([1.0, 2.0, 3.0])}, "n_acoes": 3}, f)
    (pasta / "training_history.pkl").write_bytes(b"x" * 10)
    gerados = repo.arquivar("2026-12-13_100000")
    destino = repo.dir_arquivado / "2026-12-13_100000"
    assert "qtable_gerente.npz" in gerados and not (destino / "training_history.pkl").exists()
    q = np.load(destino / "qtable_gerente.npz")
    assert q["estados"].tolist() == [[0, 1]] and q["valores"].tolist() == [[1.0, 2.0, 3.0]]
    assert [r.arquivado for r in repo.listar() if r.run_id == "2026-12-13_100000"] == [True]


def test_resultados_versionados_sao_leves():
    """Plano §4.1: nada acima de 1 MB em resultados/ (runs arquivados no git)."""
    from smarty_energy.config import _ROOT

    grandes = [
        str(p)
        for p in (_ROOT / "resultados").rglob("*")
        if p.is_file() and p.stat().st_size > 1_000_000
    ]
    assert grandes == []


# ── Configuração e controladores (fase 10.2) ──────────────────


def test_esquema_cobre_toda_a_config_com_secao():
    from smarty_energy.config import Config
    from smarty_energy.servico import configuracoes

    esquema = configuracoes.esquema()
    assert [p["nome"] for p in esquema] == list(Config().como_dict())
    por_nome = {p["nome"]: p for p in esquema}
    assert por_nome["alpha"]["pagina"] == "controladores"
    assert por_nome["bateria_cap_kwh"]["secao"] == "Bateria"
    assert por_nome["alpha"]["descricao"] == "taxa de aprendizado"


def test_salvar_e_ler_config_so_com_mudancas(tmp_path, monkeypatch):
    from smarty_energy.config import carregar_config
    from smarty_energy.servico import configuracoes

    monkeypatch.setattr(configuracoes, "DIR_CONFIGS", tmp_path)
    c = configuracoes.salvar(
        "bateria-maior",
        {"bateria_cap_kwh": 48, "alpha": 0.1},  # alpha = padrão: não vai para o arquivo
        {"fonte": "fems", "divisao": "fems-2025-mensal", "fazenda": ""},
        "Bateria de 48 kWh",
    )
    assert c["valores"] == {"bateria_cap_kwh": 48.0}
    assert c["dados"] == {"fonte": "fems", "divisao": "fems-2025-mensal"}
    assert c["descricao"].startswith("Bateria de 48 kWh")
    assert carregar_config(tmp_path / "bateria-maior.toml")["bateria_cap_kwh"] == 48.0
    with pytest.raises(EntradaInvalida):
        configuracoes.salvar("x", {"nao_existe": 1}, None)
    with pytest.raises(EntradaInvalida):
        configuracoes.salvar("../fora", {}, None)


def test_controladores_listam_o_registro():
    from smarty_energy.controladores import CONTROLADORES

    lista = operacoes.listar_controladores().controladores
    assert [c.nome for c in lista] == list(CONTROLADORES)
    rl = next(c for c in lista if c.nome == "rl")
    assert all(p.editavel_na_config for p in rl.parametros)


def test_comando_do_protocolo():
    cmd = montar_comando("protocolo", ParametrosJob(script="braco_sa", n_dias=5))
    assert cmd[1:] == ["scripts/protocolo/braco_sa.py", "5"]
    with pytest.raises(EntradaInvalida):
        montar_comando("protocolo", ParametrosJob())


# ── Dados e fazendas (FEMS) ─────────────────────────────────────


def test_fazenda_criada_vira_fonte_fems_e_dataset(tmp_path, monkeypatch):
    from smarty_energy import dados
    from smarty_energy.servico import fems
    from smarty_energy.servico.erros import Conflito
    from smarty_energy.servico.modelos import EntradaFazenda, OverrideFEMS

    monkeypatch.setattr(dados, "DIR_FAZENDAS", tmp_path / "fazendas")
    monkeypatch.setattr(fems, "DIR_DATASETS", tmp_path / "datasets")
    assert [f["id"] for f in fems.listar()] == ["FAZ-001", "FAZ-002"]

    nova = fems.criar(
        EntradaFazenda(
            nome="Teste",
            tamanho_ha=100,
            tipo="Pequena",
            id_solar="SOL-PEQ",
            overrides=[OverrideFEMS(equipamento_id="IRR-01", qtd=3)],
        )
    )
    assert nova["id"] == "FAZ-003" and not nova["referencia"]
    with pytest.raises(EntradaInvalida):
        fems.criar(EntradaFazenda(nome="X", tamanho_ha=1, tipo="Média", id_solar="EOL-MED"))

    # A fonte `fems` lê o cadastro; o override muda o consumo em relação à fazenda sem ele.
    base = dados.criar_fonte("fems", fazenda="FAZ-003").carregar()
    ref = dados.criar_fonte("fems", fazenda="FAZ-001").carregar()
    assert len(base.dias) == 365
    assert base.dias[0]["pivo_kw"].sum() != ref.dias[0]["pivo_kw"].sum()

    ds = fems.gerar_dataset("FAZ-003", None, None)
    lida = dados.criar_fonte(
        "fems-parquet",
        caminho=str(tmp_path / "datasets" / "FAZ-003_2025_20250101"),
        fazenda="FAZ-003",
    ).carregar()
    assert ds["dias"] == 365 and lida.dias[100].equals(base.dias[100])

    assert len(fems.serie("FAZ-003", 2)) == 28 * 24
    with pytest.raises(Conflito):
        fems.apagar("FAZ-001")
    fems.apagar("FAZ-003")
    with pytest.raises(NaoEncontrado):
        fems.fazenda("FAZ-003")


# ── Propostas e LLM (fase 10.4) ─────────────────────────────────


def test_proposta_de_config_vira_toml_so_ao_aprovar(tmp_path, monkeypatch):
    from smarty_energy.servico import configuracoes
    from smarty_energy.servico.erros import Conflito
    from smarty_energy.servico.modelos import EntradaProposta
    from smarty_energy.servico.propostas import Propostas

    monkeypatch.setattr(configuracoes, "DIR_CONFIGS", tmp_path / "configs")
    configuracoes.salvar("base", {"n_episodios": 3000}, {}, "")
    props = Propostas(tmp_path / "propostas")
    with pytest.raises(EntradaInvalida):
        props.criar(
            EntradaProposta(
                titulo="ruim",
                justificativa="parâmetro que não existe",
                tipo="config",
                config_nome="x",
                valores={"nao_existe": 1},
            )
        )
    p = props.criar(
        EntradaProposta(
            titulo="Bateria maior",
            justificativa="o RL esvazia a bateria antes da ponta",
            tipo="config",
            config_base="base",
            config_nome="bateria-maior",
            valores={"bateria_cap_kwh": 60},
        )
    )
    assert not (tmp_path / "configs" / "bateria-maior.toml").exists()
    aprovada = props.aprovar(p.id)
    texto = (tmp_path / "configs" / "bateria-maior.toml").read_text(encoding="utf-8")
    assert aprovada.estado == "aprovada" and "n_episodios = 3000" in texto
    assert "bateria_cap_kwh = 60" in texto
    with pytest.raises(Conflito):
        props.rejeitar(p.id, "tarde demais")


def test_proposta_de_codigo_vira_branch_sem_mexer_na_pasta(tmp_path, monkeypatch):
    import subprocess

    from smarty_energy.servico.modelos import EntradaProposta
    from smarty_energy.servico.propostas import Propostas

    repo = tmp_path / "repo"
    repo.mkdir()
    git = ["git", "-c", "user.name=T", "-c", "user.email=t@t"]
    subprocess.run([*git, "init", "-q", "-b", "main"], cwd=repo, check=True)
    (repo / "a.py").write_text("x = 1\n")
    subprocess.run([*git, "add", "."], cwd=repo, check=True)
    subprocess.run([*git, "commit", "-qm", "base"], cwd=repo, check=True)
    diff = "--- a/a.py\n+++ b/a.py\n@@ -1 +1 @@\n-x = 1\n+x = 2\n"

    props = Propostas(tmp_path / "propostas", repo=repo)
    with pytest.raises(EntradaInvalida):
        props.criar(
            EntradaProposta(
                titulo="lixo", justificativa="diff que não aplica", tipo="codigo", diff="lixo"
            )
        )
    p = props.criar(
        EntradaProposta(titulo="x vira 2", justificativa="teste do fluxo", tipo="codigo", diff=diff)
    )
    for var in ("GIT_AUTHOR", "GIT_COMMITTER"):
        monkeypatch.setenv(f"{var}_NAME", "T")
        monkeypatch.setenv(f"{var}_EMAIL", "t@t")
    aprovada = props.aprovar(p.id)
    assert aprovada.resultado == f"proposta/{p.id}"
    mostrado = subprocess.run(
        ["git", "show", f"{aprovada.resultado}:a.py"], cwd=repo, capture_output=True, text=True
    )
    assert mostrado.stdout == "x = 2\n"
    assert (repo / "a.py").read_text() == "x = 1\n"  # pasta de trabalho intacta
    status = subprocess.run(
        ["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True
    )
    assert status.stdout == ""


class _ClienteFalso:
    """Pede `listar_runs` e depois responde com texto."""

    def __init__(self):
        self.passos = 0

    def mensagem_usuario(self, texto):
        return {"role": "user", "content": texto}

    def passo(self, sistema, historico, tools):
        self.passos += 1
        nomes = {t["nome"] for t in tools}
        assert "aprovar_proposta" not in nomes and "salvar_config" not in nomes
        assert {"criar_proposta", "esperar_job", "listar_runs"} <= nomes
        if self.passos == 1:
            return (
                "vou olhar",
                [("c1", "listar_runs", {})],
                [{"role": "assistant", "content": "vou olhar"}],
            )
        return "há 1 run", [], [{"role": "assistant", "content": "há 1 run"}]

    def respostas(self, resultados):
        return [{"role": "tool", "tool_call_id": i, "content": t} for i, t in resultados]


def test_sessao_llm_usa_operacoes_como_ferramentas(tmp_path, monkeypatch, repo):
    from smarty_energy.servico.llm import SessoesLLM

    monkeypatch.setattr(operacoes, "repositorio", repo)
    monkeypatch.setenv("LLM_BASE_URL", "http://exemplo.invalido/v1")
    monkeypatch.setenv("LLM_MODEL", "falso")
    sessoes = SessoesLLM(operacoes.REGISTRO, operacoes._permitida_para_llm, tmp_path)
    sessoes.fabrica_cliente = lambda *_: _ClienteFalso()

    s = sessoes.iniciar("openai-compativel", None, "revisora", "Quantos runs há?")
    sessoes.esperar(s.id)
    sessao, eventos = sessoes.eventos(s.id)
    assert sessao.estado == "aguardando" and sessao.modelo == "falso"
    assert [e.tipo for e in eventos] == [
        "usuario",
        "assistente",
        "ferramenta",
        "resultado",
        "assistente",
    ]
    assert "2026-12-13_100000" in eventos[3].texto

    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(EntradaInvalida, match="ANTHROPIC_API_KEY"):
        sessoes.iniciar("anthropic", None, "chat", "oi")


def test_aprovar_proposta_fica_fora_do_mcp():
    from smarty_energy.api.app import operacoes_mcp

    nomes = {op.nome for op in operacoes_mcp()}
    assert "criar_proposta" in nomes
    assert not {"aprovar_proposta", "rejeitar_proposta"} & nomes
