# agente-tool-calling

![Banner](assets/banner.svg)

[![CI](https://github.com/M2-Labor/snippet_agente-tool-calling/actions/workflows/ci.yml/badge.svg)](https://github.com/M2-Labor/snippet_agente-tool-calling/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) ![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![Tests](https://img.shields.io/badge/tests-9%20passed-brightgreen)

Agente LLM com **tool-calling**: o modelo decide chamar uma ferramenta, o loop
executa, devolve o resultado ao modelo e continua até a resposta final.
Demonstra o requisito "conhecimento de agentes de IA".

## Em 30 segundos

- **Problema:** um LLM isolado não consulta dados nem executa ações reais.
- **Decisão:** loop de agente com ferramentas registradas + schema, allowlist, limite de passos e erro tratado como texto (não derruba o loop).
- **Prova:** 9 testes offline com LLM roteirizado cobrindo executor, loop, args inválidos e limite de passos.
- **Limitação:** demo usa LLM roteirizado; conectar OpenRouter/OpenAI só troca o cliente. Sem streaming.

## Como rodar

```bash
python run.py
```

A demo usa um LLM roteirizado (offline). O loop aceita qualquer cliente que
siga o formato OpenAI/OpenRouter — veja `ESPECIFICACOES` em `agente.py`.

Testes:

```bash
python -m pytest -q --cov=agente --cov-report=term
```

## O que prova

- Loop de agente com estado: mensagens `user` → `assistant` (tool_calls) → `tool` → resposta
- Registro de ferramentas com schema JSON (`somar`, `consultar_status_pedido`)
- **Argumentos inválidos e ferramenta desconhecida não derrubam o loop** (erro textual devolvido ao modelo)
- Limite de passos (`max_passos`) impede loop infinito
- LLM injetado como dependência — testes determinísticos sem chave de API

## Output real

```text
$ python run.py
ferramentas expostas ao LLM: ['somar', 'consultar_status_pedido']
pergunta: qual o status do pedido 1002?
resposta: O pedido 1002 está: aguardando pagamento.
```

## Limitação

Não implementa streaming, paralelização de tool_calls nem validação de esquema
dos argumentos pelo JSON Schema. Próximo passo: conectar um cliente real
(OpenRouter) usando `ESPECIFICACOES`.

## Estrutura

```text
agente.py     # ferramentas, executor e loop de tool-calling
run.py        # demo offline com LLM roteirizado
test_agente.py
```
