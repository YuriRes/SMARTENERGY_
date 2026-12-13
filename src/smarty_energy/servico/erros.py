"""Erros da camada de serviço. Os adaptadores traduzem para HTTP (404/400) e MCP."""


class ErroDeServico(Exception):
    """Base dos erros esperados (mensagem pensada para quem usa o dashboard)."""

    status_http = 400


class NaoEncontrado(ErroDeServico):
    status_http = 404


class EntradaInvalida(ErroDeServico):
    status_http = 400


class Conflito(ErroDeServico):
    status_http = 409
