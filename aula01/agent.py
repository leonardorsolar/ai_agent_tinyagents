import os

import requests

OPENROUTER_API_KEY = os.environ["OPENROUTER_API_KEY"]
URL = "https://openrouter.ai/api/v1/chat/completions"
MODELO = "nvidia/nemotron-3.5-super-vl:free"


def ask_llm(mensagens):
    resposta = requests.post(
        URL,
        headers={"Authorization": f"Bearer {OPENROUTER_API_KEY}"},
        json={
            "model": MODELO,
            "messages": mensagens,
            "reasoning": {"enabled": True},
        },
        timeout=120,
    )
    resposta.raise_for_status()
    return resposta.json()["choices"][0]["message"]


# mensagens = [
#     {"role": "user", "content": "Quantas letras 'r' existem na palavra 'strawberry'?"}
# ]

# resposta1 = ask_llm(mensagens)
# print("Resposta 1:", resposta1["content"])

SYSTEM_PROMPT = "Você é um assistente prestativo. Responda em uma frase."


def trace(evento, detalhe):
    print(f"[{evento}] {detalhe}")


def agent(message):
    trace("agent_start", f"Entrada: {message}")
    mensagens = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": message},
    ]
    resposta = ask_llm(mensagens)["content"]
    trace("agent_end", f"Saída: {resposta}")
    return resposta


agent("O que é um agente de IA?")
