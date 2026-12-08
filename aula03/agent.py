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
            "tools": TOOL_DEFS,
        },
        timeout=120,
    )
    resposta.raise_for_status()
    return resposta.json()["choices"][0]["message"]


def trace(evento, detalhe):
    print(f"[{evento}] {detalhe}")


SYSTEM_PROMPT = "Use as ferramentas para responder. Seja breve."


def agent(tarefa, max_voltas=5):
    trace("agent_start", f"Entrada: {tarefa}")
    mensagens = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": tarefa},
    ]

    for volta in range(1, max_voltas + 1):
        trace("llm_call", f"Volta {volta}, mensagens enviadas: {len(mensagens)}")
        resposta = ask_llm(mensagens)

        # Sem pedido de ferramenta: o modelo terminou
        if not resposta.get("tool_calls"):
            trace("agent_end", f"Saída: {resposta['content']}")
            return resposta["content"]

        # Guarda o pedido do modelo
        mensagens.append(resposta)

        # Executa cada ferramenta e guarda o resultado
        for pedido in resposta["tool_calls"]:
            nome = pedido["function"]["name"]
            args = json.loads(pedido["function"]["arguments"])
            if nome in tools:
                resultado = str(tools[nome](**args))
            else:
                resultado = f"Ferramenta desconhecida: {nome}"
            trace("tool_result", f"{nome}({args}) → {resultado}")
            mensagens.append({
                "role": "tool",
                "tool_call_id": pedido["id"],
                "content": resultado,
            })

    trace("agent_end", "Limite de voltas atingido")
    return "Limite de voltas atingido"


agent("Some 10 e 5. Depois, some 100 ao resultado.")