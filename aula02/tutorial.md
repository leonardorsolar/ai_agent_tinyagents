# Aula 02: Ferramentas são um dicionário

Um dicionário de funções. Uma linha para chamar a função certa.

Na [Aula 01](../aula01/tutorial.md), o agente só conversava. Agora ele vai usar ferramentas: o modelo escolhe uma função, e o seu código a executa.

**Ao final, você vai saber:**

- guardar ferramentas em um dicionário;
- descrever essas ferramentas para o LLM;
- executar a ferramenta que o modelo pedir.

**Você vai precisar de:** a chave de API e a biblioteca `requests` da Aula 01. A chave daquela aula vale só 1 dia: se expirou, [crie outra](../aula01/tutorial.md#passo-1-crie-sua-chave-de-api).

**Lição de referência:** [Tools = Dict](https://tinyagents.dev/lesson/tools) (em inglês)

## A ideia principal

O LLM não executa código. Ele só devolve um pedido, como "chame `add` com `a=10` e `b=5`". Quem executa é o seu programa.

```text
pergunta  →  LLM  →  pedido: add(a=10, b=5)  →  seu código executa  →  15
```

É o que acontece quando o ChatGPT ou o Claude pesquisa na web: o modelo pede a pesquisa, e um programa a realiza.

## Passo 1: Crie o dicionário de ferramentas

Na pasta `aula02`, crie o arquivo `agent.py` e cole:

```python
import json
import os

import requests

OPENROUTER_API_KEY = os.environ["OPENROUTER_API_KEY"]
URL = "https://openrouter.ai/api/v1/chat/completions"
MODELO = "nvidia/nemotron-3.5-super-vl:free"

tools = {
    "add": lambda a, b: a + b,
    "upper": lambda text: text.upper(),
}
```

Cada nome aponta para uma função: `add` soma dois números e `upper` deixa um texto em maiúsculas. `lambda` é um jeito curto de escrever uma função em uma linha.

A chave agora vem de uma variável de ambiente, para não ficar escrita no código. Você vai defini-la no Passo 5.

## Passo 2: Descreva as ferramentas para o LLM

O modelo não vê o seu código. Ele precisa de uma descrição de cada ferramenta, em um formato chamado **JSON Schema**. Cole no final do arquivo:

```python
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
```

| Campo | O que diz ao modelo |
|---|---|
| `name` | O nome da ferramenta. Deve ser igual ao do dicionário `tools`. |
| `description` | Para que ela serve. O modelo usa isso para decidir quando pedi-la. |
| `properties` | Quais argumentos ela recebe e o tipo de cada um. |
| `required` | Quais argumentos são obrigatórios. |

## Passo 3: Envie as descrições na chamada

A função `ask_llm` é a mesma da Aula 01, com uma linha nova: `"tools": TOOL_DEFS`. Cole no final do arquivo:

```python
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
```

Quando o modelo quer uma ferramenta, a mensagem dele traz o campo `tool_calls`, parecido com este:

```json
{"tool_calls": [{"function": {"name": "add", "arguments": "{\"a\": 10, \"b\": 5}"}}]}
```

Repare que `arguments` é um texto. Por isso vamos usar `json.loads`, que o transforma em um dicionário do Python.

## Passo 4: Execute a ferramenta pedida

Cole no final do arquivo:

```python
def trace(evento, detalhe):
    print(f"[{evento}] {detalhe}")


def agent(message):
    trace("agent_start", f"Entrada: {message}")
    resposta = ask_llm([{"role": "user", "content": message}])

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


agent("Some 10 e 5")
agent("O que é Python? Responda em uma frase.")
```

A linha mais importante é `tools[nome](**args)`:

1. `tools[nome]` busca a função no dicionário.
2. `(**args)` chama a função, usando cada item de `args` como argumento.

Com o pedido do exemplo, ela equivale a `add(a=10, b=5)`.

## Passo 5: Execute

No terminal, dentro da pasta `aula02`, defina a chave e rode o programa:

```bash
export OPENROUTER_API_KEY="sua-chave"
python3 agent.py
```

No Windows (PowerShell), use:

```powershell
$env:OPENROUTER_API_KEY="sua-chave"
python agent.py
```

O resultado deve ser parecido com:

```text
[agent_start] Entrada: Some 10 e 5
[tool_call] add({'a': 10, 'b': 5})
[agent_end] Saída: 15
[agent_start] Entrada: O que é Python? Responda em uma frase.
[agent_end] Saída: Python é uma linguagem de programação simples e versátil.
```

Na primeira pergunta, o modelo pediu uma ferramenta. Na segunda, respondeu direto. **Quem decide é o modelo**, então isso pode variar: às vezes ele faz uma conta simples sem pedir `add`.

> **E os frameworks?** O `@tool` do LangChain e o registro de ferramentas do CrewAI montam essas mesmas peças para você: as funções e suas descrições.

## Se algo der errado

| Erro | Causa provável | O que fazer |
|---|---|---|
| `KeyError: 'OPENROUTER_API_KEY'` | A chave não foi definida neste terminal. | Repita o primeiro comando do Passo 5. |
| `404` | O modelo não está disponível ou não aceita ferramentas. | Escolha outro modelo `:free` que aceite ferramentas (`tools`). |
| O modelo nunca pede a ferramenta | Ele preferiu responder direto. | Peça de forma clara: "Use a ferramenta add para somar 10 e 5". |

Para os erros `401` e `429`, veja a [tabela da Aula 01](../aula01/tutorial.md#se-algo-der-errado).

## Pratique

1. Peça ao agente: "Coloque em maiúsculas: bom dia". Qual ferramenta ele usou?
2. Crie a ferramenta `multiply`, que multiplica dois números. Lembre-se de mudar os dois lugares: `tools` e `TOOL_DEFS`.
3. Peça: "Some 10 e 5 e depois multiplique o resultado por 2". O agente chegou ao resultado final? Por quê?

## Resumo

- Ferramentas são funções guardadas em um dicionário.
- `TOOL_DEFS` conta ao modelo quais ferramentas existem e o que cada uma recebe.
- O modelo pede; o seu código executa com `tools[nome](**args)`.
- Este agente executa só uma ferramenta por pergunta e não devolve o resultado ao modelo. Na próxima lição, [O Loop do Agente](https://tinyagents.dev/lesson/agent-loop) (em inglês), ele poderá usar várias em sequência.
