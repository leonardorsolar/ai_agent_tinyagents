# Aula 03: O loop do agente

Chamar o modelo, executar a ferramenta, devolver o resultado. Repetir até terminar.

Na [Aula 02](../aula02/tutorial.md), o agente executava uma ferramenta e parava. Agora ele vai continuar: vê o resultado, decide o próximo passo e só para quando tem a resposta. As próximas aulas se baseiam neste ciclo.

**Ao final, você vai saber:**

- explicar o que é o loop do agente;
- devolver ao modelo o resultado de uma ferramenta;
- ligar cada resultado ao seu pedido com `tool_call_id`;
- impedir que o agente rode para sempre.

**Você vai precisar de:** Python 3 e uma chave de API do OpenRouter. Se não tem uma ou se a sua expirou, [crie outra](../aula01/tutorial.md#passo-1-crie-sua-chave-de-api). O código começa do zero: não é preciso ter os arquivos das aulas anteriores.

**Lição de referência:** [The Agent Loop](https://tinyagents.dev/lesson/agent-loop) (em inglês)

## A ideia principal

Imagine este pedido: "Some 10 e 5. Depois, some 100 ao resultado."

O agente da Aula 02 faria a primeira soma e pararia no 15. Para fazer a segunda, o modelo precisa **ver** o 15. A solução é devolver o resultado a ele e perguntar de novo:

```mermaid
flowchart TD
    M("Criar mensagens") --> L("Perguntar ao LLM")
    L --> D{"tool_calls?"}
    D -->|não| R("Retornar resposta")
    D -->|sim| F("Executar ferramenta")
    F --> L
    style R fill:#ecfdf5,stroke:#10b981,color:#065f46
```

Compare com o diagrama da Aula 02: a novidade é a seta que volta para o LLM. Ela é o **loop**, ou seja, a repetição.

Cada volta começa com uma chamada ao modelo. **Quem decide quando parar é o modelo:** se a resposta dele não traz `tool_calls`, o trabalho terminou.

Você já viu isso acontecer. Quando o Claude analisa um projeto, ele pesquisa arquivos, lê, pesquisa de novo e só então responde. Quando o ChatGPT executa um código e encontra um erro, ele corrige e tenta outra vez.

## Passo 1: Prepare o projeto

Nesta aula, tudo é criado do zero na pasta `aula03`.

1. Na pasta `aula03`, crie um arquivo com o nome exato `.env`. Escreva nele esta linha, trocando `sua-chave` pela sua chave, e salve:

```text
OPENROUTER_API_KEY=sua-chave
```

2. Abra o terminal **dentro da pasta `aula03`**, crie o ambiente virtual, ative-o e instale as bibliotecas.

No Linux ou no macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install requests python-dotenv
```

No Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install requests python-dotenv
```

Quando o ambiente está ativo, `(.venv)` aparece no começo da linha do terminal. Ao abrir outro terminal, repita só o segundo comando.

> **Atenção:** o `.env` contém sua chave, então não o envie para o GitHub. Neste repositório, o `.gitignore` já faz o Git ignorá-lo.

## Passo 2: Crie as ferramentas

Na pasta `aula03`, crie o arquivo `agent.py` e cole:

```python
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
```

| Parte | Para que serve |
|---|---|
| `load_dotenv()` | Lê o `.env`, para o programa encontrar a chave. |
| `tools` | Guarda as funções que o programa pode executar: `add` soma e `upper` deixa o texto em maiúsculas. |
| `TOOL_DEFS` | Descreve essas funções para o modelo, que não vê o seu código. |

## Passo 3: Crie a chamada ao modelo

Cole no final do arquivo:

```python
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
```

- `ask_llm` envia a lista de mensagens e as descrições das ferramentas. Ela devolve a mensagem completa do modelo, com o campo `tool_calls` quando ele pede uma ferramenta.
- `trace` mostra na tela o que está acontecendo.

Essas peças são as mesmas da Aula 02. A novidade vem agora.

## Passo 4: Entenda como devolver um resultado

A API não guarda a conversa, como vimos na Aula 01. Por isso, a cada volta enviamos a lista inteira de mensagens, que vai crescendo:

```text
1. system:     Use as ferramentas para responder...
2. user:       Some 10 e 5. Depois, some 100 ao resultado.
3. assistant:  (pedido call_1: add(a=10, b=5))
4. tool:       (resultado de call_1: 15)
```

A linha 4 traz um papel (`role`) novo: `tool`, usado para entregar o resultado de uma ferramenta. No código, essa mensagem fica assim:

```json
{"role": "tool", "tool_call_id": "call_1", "content": "15"}
```

O `tool_call_id` diz a qual pedido o resultado pertence. O modelo pode pedir duas ferramentas de uma vez, e cada pedido vem com um `id` próprio. É como a senha de uma lanchonete: com vários pedidos no balcão, o número mostra qual é o de cada um.

## Passo 5: Escreva o loop

Cole no final do `agent.py`:

```python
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
```

### Entenda o código

Há dois `for`, um dentro do outro. O de fora repete as voltas. O de dentro executa todas as ferramentas pedidas em uma volta.

| Trecho | O que faz |
|---|---|
| `for volta in range(1, max_voltas + 1)` | Repete o ciclo, no máximo 5 vezes. |
| `if not resposta.get("tool_calls")` | Verifica se o modelo terminou. Se sim, o `return` encerra a função e, com ela, o loop. |
| `mensagens.append(resposta)` | Guarda o pedido do modelo. Ele precisa vir antes dos resultados. |
| `for pedido in resposta["tool_calls"]` | Passa por todos os pedidos. Na Aula 02, só o primeiro era executado. |
| `mensagens.append({"role": "tool", ...})` | Guarda o resultado, para o modelo vê-lo na próxima volta. |

> **Por que limitar as voltas?** O modelo pode se confundir e pedir ferramentas sem parar. Cada volta é uma chamada à API, que leva tempo e, em modelos pagos, custa dinheiro. O `max_voltas` é o freio de segurança.

## Passo 6: Execute

No terminal, dentro da pasta `aula03` e com o ambiente virtual ativo (no Windows, use `python`):

```bash
python3 agent.py
```

O resultado deve ser parecido com:

```text
[agent_start] Entrada: Some 10 e 5. Depois, some 100 ao resultado.
[llm_call] Volta 1, mensagens enviadas: 2
[tool_result] add({'a': 10, 'b': 5}) → 15
[llm_call] Volta 2, mensagens enviadas: 4
[tool_result] add({'a': 15, 'b': 100}) → 115
[llm_call] Volta 3, mensagens enviadas: 6
[agent_end] Saída: O resultado é 115.
```

Acompanhe o que aconteceu:

1. **Volta 1:** o modelo pediu a primeira soma.
2. **Volta 2:** ele viu o 15 e o usou na segunda soma.
3. **Volta 3:** ele viu o 115, não pediu mais nada e respondeu.

A lista cresceu de 2 para 4 e depois para 6 mensagens: cada volta acrescentou um pedido e um resultado.

### Compare com outras tarefas

Troque a última linha do arquivo por estas e execute de novo:

```python
agent("Some 10 e 5")
agent("Some 3 e 4 e coloque 'olá' em maiúsculas")
```

| Tarefa | O que costuma acontecer |
|---|---|
| Some 10 e 5 | Uma ferramenta e duas voltas: uma para pedir, outra para responder. |
| Some 3 e 4 e coloque 'olá' em maiúsculas | Duas ferramentas. Como uma não depende da outra, o modelo pode pedir as duas na mesma volta. |

O modelo decide o caminho, então o número de voltas pode variar.

> **E os frameworks?** Este ciclo é o coração do `AgentExecutor` do LangChain. Os frameworks acrescentam recursos em volta, mas a ideia central é a que você acabou de escrever.

Ao terminar, use `deactivate` para sair do ambiente virtual.

## Se algo der errado

| Erro | Causa provável | O que fazer |
|---|---|---|
| `KeyError: 'OPENROUTER_API_KEY'` | O programa não encontrou a chave no `.env`. | Confira se o arquivo está salvo na pasta `aula03`, se o nome é `.env` e se ele tem a linha do Passo 1. |
| `ModuleNotFoundError` | O ambiente virtual não está ativo ou faltam as bibliotecas. | Ative o ambiente e repita a instalação do Passo 1. |
| `400` a partir da volta 2 | As mensagens estão incompletas ou fora de ordem. | Confira se `mensagens.append(resposta)` vem antes do `for pedido` e se o `tool_call_id` usa `pedido["id"]`. |
| `Limite de voltas atingido` | A tarefa precisa de mais voltas, ou o modelo está se repetindo. | Veja os `tool_result` na tela. Se ele estava avançando, aumente o limite: `agent("...", max_voltas=10)`. |
| O agente responde sem usar ferramentas | O modelo fez a conta sozinho. | Peça de forma clara: "Use a ferramenta add". |

Para outros erros, veja as tabelas da [Aula 02](../aula02/tutorial.md#se-algo-der-errado) e da [Aula 01](../aula01/tutorial.md#se-algo-der-errado).

## Pratique

1. Execute `agent("Some 10 e 5. Depois, some 100 ao resultado.", max_voltas=1)`. O que aconteceu? Por que uma volta não basta?
2. Crie a ferramenta `multiply` em `tools` e em `TOOL_DEFS`. Depois, repita o desafio da Aula 02: "Some 10 e 5 e depois multiplique o resultado por 2". O que mudou?
3. Peça algo que não precise de ferramenta, como "Diga bom dia". Quantas voltas o agente deu?

## Resumo

- O loop do agente é: chamar o modelo, executar as ferramentas, devolver os resultados e repetir.
- O modelo decide quando parar: uma resposta sem `tool_calls` é a resposta final.
- Cada resultado volta em uma mensagem `tool`, ligada ao pedido pelo `tool_call_id`.
- A lista de mensagens cresce a cada volta, e é por ela que o modelo sabe o que já foi feito.
- `max_voltas` impede que o agente rode para sempre.
- Cada chamada de `agent()` ainda começa do zero. Na próxima lição, [Conversa = Lista de Mensagens](https://tinyagents.dev/lesson/conversation) (em inglês), o agente vai se lembrar do que você disse antes.
