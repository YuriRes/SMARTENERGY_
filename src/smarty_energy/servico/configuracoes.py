"""Configuração tipada para a tela (plano da etapa 10, D6 e §5).

- ``esquema()`` descreve cada parâmetro de ``config.Config``: tipo, padrão, seção e
  descrição. Seção e descrição saem dos comentários do próprio ``config.py``, então um
  parâmetro novo no Python aparece na tela sem mexer no front.
- ``ler`` e ``salvar`` trabalham com os arquivos TOML de ``configs/``, que guardam só o
  que muda em relação aos padrões, mais a seção ``[dados]``. É o mesmo arquivo que o
  ``main.py --config`` lê, e ele é gravado junto com cada run (rastreio).
"""

from __future__ import annotations

import ast
import inspect
import io
import re
import tokenize
from dataclasses import fields

import tomllib

from ..config import _CHAVES_DADOS, Config, carregar_secao_dados
from .erros import EntradaInvalida, NaoEncontrado
from .jobs import DIR_CONFIGS

_NOME = re.compile(r"^[a-z0-9][a-z0-9_\-]{0,40}$")
SECAO_CONTROLADORES = "Treinamento"


def _comentarios_por_linha(fonte: str) -> dict[int, str]:
    out: dict[int, str] = {}
    for tok in tokenize.generate_tokens(io.StringIO(fonte).readline):
        if tok.type == tokenize.COMMENT:
            out[tok.start[0]] = tok.string.lstrip("#").strip()
    return out


def _titulo_secao(texto: str) -> str:
    """'Despacho da bateria (calibrado ...):' → 'Despacho da bateria'."""
    return re.split(r"\s*[(:—]|\s-\s", texto, maxsplit=1)[0].strip().rstrip(".")


def esquema() -> list[dict]:
    """Um item por parâmetro: nome, tipo, padrão, seção, página e descrição."""
    fonte = inspect.getsource(Config)
    linhas = fonte.splitlines()
    comentarios = _comentarios_por_linha(fonte)
    classe = ast.parse(fonte).body[0]
    padroes = Config().como_dict()
    tipos = {f.name: f.type for f in fields(Config)}

    itens, secao, fim_anterior = [], "Geral", 0
    for no in classe.body:
        if not isinstance(no, ast.AnnAssign) or not isinstance(no.target, ast.Name):
            fim_anterior = no.end_lineno or no.lineno
            continue
        nome = no.target.id
        # Bloco de comentários entre o campo anterior e este: a 1ª linha dá a seção.
        bloco = [
            comentarios[n]
            for n in range(fim_anterior + 1, no.lineno)
            if n in comentarios and linhas[n - 1].strip().startswith("#")
        ]
        nota = ""
        if bloco:
            secao = _titulo_secao(bloco[0]) or secao
            nota = " ".join(bloco[1:]) if len(bloco) > 1 else ""
        descricao = " ".join(
            comentarios[n]
            for n in range(no.lineno, (no.end_lineno or no.lineno) + 1)
            if n in comentarios
        )
        itens.append(
            {
                "nome": nome,
                "tipo": "int" if tipos[nome] == "int" else "float",
                "padrao": padroes[nome],
                "secao": secao,
                "pagina": "controladores" if secao == SECAO_CONTROLADORES else "ambiente",
                "descricao": descricao,
                "nota": nota,
            }
        )
        fim_anterior = no.end_lineno or no.lineno
    return itens


def _caminho(nome: str):
    nome = nome.removesuffix(".toml")
    if not _NOME.match(nome):
        raise EntradaInvalida(
            "Nome de config inválido: use letras minúsculas, números, '-' ou '_' (até 40)."
        )
    return DIR_CONFIGS / f"{nome}.toml", nome


def ler(nome: str) -> dict:
    """Valores que o arquivo muda, a seção [dados] e o comentário de cabeçalho."""
    caminho, nome = _caminho(nome)
    if not caminho.exists():
        raise NaoEncontrado(f"Config '{nome}.toml' não existe em configs/.")
    with open(caminho, "rb") as f:
        bruto = tomllib.load(f)
    bruto.pop("dados", None)
    cabecalho = []
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        if not linha.startswith("#"):
            break
        cabecalho.append(linha.lstrip("#").strip())
    return {
        "nome": nome,
        "valores": bruto,
        "dados": carregar_secao_dados(caminho),
        "descricao": "\n".join(cabecalho).strip(),
    }


def _toml_valor(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    texto = str(v).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{texto}"'


def salvar(nome: str, valores: dict, dados: dict | None, descricao: str = "") -> dict:
    """Valida (nomes e tipos, como o ``main.py``) e grava ``configs/<nome>.toml``.

    Só os valores diferentes do padrão são gravados.
    """
    caminho, nome = _caminho(nome)
    try:
        Config.de_dict(valores)
    except ValueError as e:
        raise EntradaInvalida(str(e)) from e
    padroes = Config().como_dict()
    mudancas = {k: v for k, v in valores.items() if v != padroes[k]}
    dados = {k: v for k, v in (dados or {}).items() if v not in (None, "")}
    desconhecidas = set(dados) - _CHAVES_DADOS
    if desconhecidas:
        raise EntradaInvalida(f"Chaves desconhecidas em [dados]: {sorted(desconhecidas)}")

    linhas = [f"# {t}".rstrip() for t in (descricao or "").strip().splitlines()]
    linhas.append("# Gravado pelo dashboard; só os parâmetros que mudam em relação a config.py.")
    linhas.append("")
    linhas += [f"{k} = {_toml_valor(v)}" for k, v in mudancas.items()]
    if dados:
        linhas += ["", "[dados]"]
        linhas += [f"{k} = {_toml_valor(v)}" for k, v in dados.items()]
    DIR_CONFIGS.mkdir(exist_ok=True)
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return ler(nome)
