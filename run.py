"""Demo executável do agente com tool-calling (LLM roteirizado, offline).

Mostra o loop completo: o LLM pede uma ferramenta → o agente executa →
devolve o resultado → o LLM responde. O mesmo loop aceita um cliente real
(OpenAI/OpenRouter) trocando o ``llm_roteirizado``.

Uso::

    python run.py
"""

from __future__ import annotations

from agente import ESPECIFICACOES, Message, rodar_agente


def llm_roteirizado(mensagens: list[Message]) -> Message:
    """Simula um LLM que consulta o pedido e depois responde.

    Args:
        mensagens: Histórico da conversa em formato de mensagens.

    Returns:
        Mensagem pedindo a ferramenta na 1ª rodada ou a resposta final.
    """
    ultima = mensagens[-1]
    if ultima.get("role") == "user":
        return {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {
                    "id": "call_1",
                    "type": "function",
                    "function": {
                        "name": "consultar_status_pedido",
                        "arguments": '{"pedido_id": "1002"}',
                    },
                }
            ],
        }
    status = ultima.get("content", "")
    return {"role": "assistant", "content": f"O pedido 1002 está: {status}."}


def main() -> int:
    """Executa a demo e imprime o resultado.

    Returns:
        ``0`` em sucesso.
    """
    print("ferramentas expostas ao LLM:", [e["function"]["name"] for e in ESPECIFICACOES])
    print("pergunta: qual o status do pedido 1002?")
    print("resposta:", rodar_agente(llm_roteirizado, "qual o status do pedido 1002?"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
