"""Agente LLM com tool-calling: loop de decisão + execução de ferramentas.

O loop recebe um cliente LLM injetado (qualquer função que aceite a lista de
mensagens e devolva uma mensagem no formato OpenAI). Assim os testes rodam
offline com um LLM roteirizado e o mesmo código funciona com OpenRouter/OpenAI.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

Message = dict[str, Any]
LLM = Callable[[list[Message]], Message]

_MAX_PASSOS_PADRAO = 5

_PEDIDOS: dict[str, str] = {
    "1001": "enviado",
    "1002": "aguardando pagamento",
    "1003": "entregue",
}


def somar(a: float, b: float) -> str:
    """Soma dois números.

    Args:
        a: Primeiro número.
        b: Segundo número.

    Returns:
        Resultado da soma como texto.
    """
    return str(a + b)


def consultar_status_pedido(pedido_id: str) -> str:
    """Consulta o status de um pedido pelo id.

    Args:
        pedido_id: Identificador do pedido.

    Returns:
        Status do pedido ou mensagem de não encontrado.
    """
    return _PEDIDOS.get(str(pedido_id), "pedido não encontrado")


FERRAMENTAS: dict[str, Callable[..., str]] = {
    "somar": somar,
    "consultar_status_pedido": consultar_status_pedido,
}

ESPECIFICACOES: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "somar",
            "description": "Soma dois números",
            "parameters": {
                "type": "object",
                "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
                "required": ["a", "b"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_status_pedido",
            "description": "Consulta o status de um pedido",
            "parameters": {
                "type": "object",
                "properties": {"pedido_id": {"type": "string"}},
                "required": ["pedido_id"],
            },
        },
    },
]


def executar_ferramenta(nome: str, argumentos: str) -> str:
    """Executa uma ferramenta pelo nome, com argumentos em JSON.

    Args:
        nome: Nome da ferramenta registrada.
        argumentos: String JSON com os argumentos.

    Returns:
        Resultado textual ou mensagem de erro (nunca levanta exceção).
    """
    ferramenta = FERRAMENTAS.get(nome)
    if ferramenta is None:
        return f"ERRO: ferramenta desconhecida: {nome!r}"

    try:
        params = json.loads(argumentos or "{}")
    except json.JSONDecodeError:
        return "ERRO: argumentos JSON inválidos"

    if not isinstance(params, dict):
        return "ERRO: argumentos devem ser um objeto JSON"

    try:
        return ferramenta(**params)
    except (TypeError, ValueError) as e:
        return f"ERRO: {e}"


def rodar_agente(llm: LLM, pergunta: str, max_passos: int = _MAX_PASSOS_PADRAO) -> str:
    """Executa o loop de tool-calling até o LLM responder sem ferramentas.

    Args:
        llm: Função que recebe as mensagens e devolve a próxima mensagem.
        pergunta: Pedido inicial do usuário.
        max_passos: Limite de chamadas ao LLM (evita loop infinito).

    Returns:
        Resposta final em texto ou mensagem de erro quando o limite é atingido.
    """
    mensagens: list[Message] = [{"role": "user", "content": pergunta}]

    for _ in range(max_passos):
        resposta = llm(mensagens)
        tool_calls = resposta.get("tool_calls")
        if not tool_calls:
            return str(resposta.get("content", ""))

        mensagens.append(resposta)
        for chamada in tool_calls:
            funcao = chamada.get("function", {})
            nome = str(funcao.get("name", ""))
            argumentos = str(funcao.get("arguments", "{}"))
            resultado = executar_ferramenta(nome, argumentos)
            mensagens.append(
                {
                    "role": "tool",
                    "tool_call_id": chamada.get("id", ""),
                    "content": resultado,
                }
            )

    return "ERRO: limite de passos excedido"
