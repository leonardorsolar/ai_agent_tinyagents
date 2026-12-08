import json
import os

import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.environ["OPENROUTER_API_KEY"]
URL = "https://openrouter.ai/api/v1/chat/completions"
MODELO = "nvidia/nemotron-3.5-super-vl:free"

tools = {
    "add": lambda a, b: a + b,
    "upper": lambda text: text.upper(),
}

TOOL_DEFS = [
    {"type": "function", "function": {
        "name": "add",
        "description": "Soma dois números",
        "parameters": {
            "type": "object",
            "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
            "required": ["a", "b"],
        },
    }},
    {"type": "function", "function": {
        "name": "upper",
        "description": "Converte um texto para letras maiúsculas",
        "parameters": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
    }},
]


def ask_llm(mensagens):
    resposta = requests.post(
        URL,
        headers={"Authorization": f"Bearer {OPENROUTER_API_KEY}"},
        json={
            "model": MODELO,
            "messages": mensagens,
            "reasoning": {"enabled": True},
            "tools": TOOL_DEFS,  # linha nova
        },
        timeout=120,
    )
    resposta.raise_for_status()
    return resposta.json()["choices"][0]["message"]


def trace(evento, detalhe):
    print(f"[{evento}] {detalhe}")


def agent(message):
    trace("agent_start", f"Entrada: {message}")
    resposta = ask_llm([{"role": "user", "content": message}])

    #print("Resposta do LLM:", resposta)

    if resposta.get("tool_calls"):
        pedido = resposta["tool_calls"][0]["function"]
        nome = pedido["name"]
        args = json.loads(pedido["arguments"])
        trace("tool_call", f"{nome}({args})")
        if nome in tools:
            saida = str(tools[nome](**args))
        else:
            saida = f"Ferramenta desconhecida: {nome}"
    else:
        saida = resposta["content"]

    trace("agent_end", f"Saída: {saida}")
    return saida

agent("Qual modelo você está usando? Responda em uma frase.")
agent("Some 10 e 5")
#agent("O que é Python? Responda em uma frase.")
