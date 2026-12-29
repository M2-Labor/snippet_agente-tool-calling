"""Testes offline do loop de tool-calling."""

from __future__ import annotations

from agente import Message, executar_ferramenta, rodar_agente


def test_executa_ferramenta_somar() -> None:
    """Ferramenta somar recebe argumentos via JSON."""
    assert executar_ferramenta("somar", '{"a": 2, "b": 3}') == "5"


def test_consulta_status_existente() -> None:
    """Status de pedido existente é retornado."""
    assert executar_ferramenta("consultar_status_pedido", '{"pedido_id": "1001"}') == "enviado"


def test_status_inexistente() -> None:
    """Pedido desconhecido retorna aviso."""
    assert "não encontrado" in executar_ferramenta("consultar_status_pedido", '{"pedido_id": "9999"}')


def test_ferramenta_desconhecida() -> None:
    """Ferramenta não registrada retorna erro textual."""
    assert executar_ferramenta("apagar_tudo", "{}") == "ERRO: ferramenta desconhecida: 'apagar_tudo'"


def test_argumentos_json_invalido() -> None:
    """JSON quebrado não derruba o loop."""
    assert executar_ferramenta("somar", "{quebrado") == "ERRO: argumentos JSON inválidos"


def test_argumentos_nao_objeto() -> None:
    """Argumentos que não são objeto JSON são rejeitados."""
    assert executar_ferramenta("somar", "[1, 2]") == "ERRO: argumentos devem ser um objeto JSON"


def test_argumentos_faltando() -> None:
    """Argumentos ausentes viram erro textual."""
    assert executar_ferramenta("somar", '{"a": 1}').startswith("ERRO:")


def test_loop_chama_ferramenta_e_finaliza() -> None:
    """Loop executa a ferramenta e devolve a resposta final do LLM."""
    chamadas: list[int] = []

    def llm(mensagens: list[Message]) -> Message:
        chamadas.append(len(mensagens))
        if mensagens[-1]["role"] == "user":
            return {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "id": "call_1",
                        "type": "function",
                        "function": {"name": "somar", "arguments": '{"a": 40, "b": 2}'},
                    }
                ],
            }
        return {"role": "assistant", "content": f"resultado={mensagens[-1]['content']}"}

    resposta = rodar_agente(llm, "quanto é 40 + 2?")
    assert resposta == "resultado=42"
    assert chamadas == [1, 3]


def test_limite_de_passos() -> None:
    """LLM que só pede ferramenta para quando max_passos acaba."""

    def llm_loop(mensagens: list[Message]) -> Message:
        return {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {
                    "id": "x",
                    "type": "function",
                    "function": {"name": "somar", "arguments": '{"a": 1, "b": 1}'},
                }
            ],
        }

    assert rodar_agente(llm_loop, "loop", max_passos=3) == "ERRO: limite de passos excedido"
