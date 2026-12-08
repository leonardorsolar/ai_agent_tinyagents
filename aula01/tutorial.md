# Aula 01: O agente é uma função

Uma função. Um HTTP POST.

Nesta aula você vai escrever um programa em Python que envia uma pergunta para um modelo de IA e mostra a resposta. Depois, vai transformar essa chamada em um agente e continuar a conversa com uma segunda pergunta.

**Ao final, você vai saber:**

- criar uma chave de API no OpenRouter;
- enviar uma instrução para um LLM com Python;
- ler a resposta do modelo;
- criar um agente e mudar seu comportamento com a mensagem de sistema;
- manter o histórico de uma conversa.

**Você vai precisar de:** Python 3, VS Code e uma conta no [OpenRouter](https://openrouter.ai/pt-BR).

**Lição de referência:** [The Agent Function](https://tinyagents.dev/lesson/agent-function) (em inglês)

## A ideia principal

Um agente de IA começa com uma função: ela recebe um texto, envia para um LLM e devolve a resposta.

```text
sua pergunta  →  função em Python  →  LLM (pela internet)  →  resposta
```

No código desta aula, a função se chama `agent()`, e o envio ao LLM é um HTTP POST para um endereço que termina em `/completions`:

```mermaid
flowchart LR
    M("Sua mensagem") --> A("agent()")
    A --> P("POST /completions")
    P --> R("Resposta")
```

Quatro termos que vão aparecer bastante:

| Termo | O que é |
|---|---|
| **LLM** | O modelo de IA que lê e gera texto. |
| **API** | O endereço na internet que o seu programa usa para falar com o modelo. |
| **Chave de API** | Uma senha que identifica você para a API. |
| **OpenRouter** | Um serviço que dá acesso a vários modelos com uma única chave. |

## Passo 1: Crie sua chave de API

1. Acesse o [OpenRouter](https://openrouter.ai/pt-BR) e entre na sua conta.
2. Clique em **Obter chave API** e depois em **Nova chave**.
3. Preencha os campos:
   - **Nome:** `test_llm`
   - **Expiração:** 1 dia
   - **Limite de créditos:** $50 (é o máximo que a chave pode gastar; nesta aula usaremos um modelo gratuito)
4. Copie a chave, que começa com `sk-or-v1-`, e salve em um lugar seguro.

> **Atenção:** a chave funciona como uma senha. Não a compartilhe, não a mostre em prints e não a envie para o GitHub.

## Passo 2: Escolha um modelo gratuito

1. No menu, vá em **Modelos > Todos os modelos**.
2. Na busca, digite `free`.
3. Clique em **Nvidia: Nemotron 3.5**.
4. Clique em **API** para ver o código de exemplo.
5. No código, encontre o campo `model` e copie o identificador:

```text
nvidia/nemotron-3.5-super-vl:free
```

O final `:free` indica a versão gratuita. A lista de modelos muda com o tempo: se este não aparecer, escolha outro com `:free` e use o identificador dele.

## Passo 3: Prepare o projeto

1. No VS Code, abra a pasta da aula e crie o arquivo `agent.py`.
2. Abra o terminal e instale a biblioteca `requests`, que faz chamadas pela internet:

```bash
python3 -m pip install requests
```

No Windows, use `python` no lugar de `python3`.

3. No mesmo terminal, guarde sua chave em uma **variável de ambiente**, trocando `sua-chave` pela chave do Passo 1.

No Linux ou no macOS:

```bash
export OPENROUTER_API_KEY="sua-chave"
```

No Windows (PowerShell):

```powershell
$env:OPENROUTER_API_KEY="sua-chave"
```

Uma variável de ambiente é um valor que fica no terminal, fora do código. Assim, você pode compartilhar o `agent.py` sem expor a chave.

> **Atenção:** a variável só vale para o terminal em que foi definida. Se você fechar esse terminal ou abrir outro, execute o comando de novo.

## Passo 4: Envie sua primeira instrução

O site mostra um exemplo pronto com duas chamadas. Aqui vamos usar uma versão organizada na função `ask_llm` ("pergunte ao LLM") e começar com uma chamada só.

Cole este código no `agent.py`. Não escreva a chave nele: o programa vai buscá-la na variável que você definiu no Passo 3.

```python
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


mensagens = [
    {"role": "user", "content": "Quantas letras 'r' existem na palavra 'strawberry'?"}
]

resposta1 = ask_llm(mensagens)
print("Resposta 1:", resposta1["content"])
```

Salve o arquivo e execute no mesmo terminal do Passo 3:

```bash
python3 agent.py
```

A resposta pode demorar alguns segundos. O texto varia a cada execução, mas deve ser parecido com:

```text
Resposta 1: A palavra "strawberry" tem 3 letras "r".
```

### Entenda o código

| Trecho | O que faz |
|---|---|
| `os.environ["OPENROUTER_API_KEY"]` | Lê a chave da variável de ambiente. |
| `ask_llm(mensagens)` | Recebe a lista de mensagens, envia ao LLM e devolve a mensagem dele. |
| `requests.post(...)` | Envia os dados para a API. |
| `Authorization` | Apresenta sua chave. O `f` antes das aspas coloca o valor da variável dentro do texto. |
| `model` | Diz qual modelo vai responder. |
| `messages` | Leva a lista de mensagens da conversa. |
| `role` | Diz quem falou: `user` é você, `assistant` é o modelo. |
| `reasoning` | Pede que o modelo raciocine antes de responder. |
| `raise_for_status()` | Interrompe o programa e mostra o erro se a API recusar a chamada. |
| `["choices"][0]["message"]` | Pega a mensagem do modelo dentro da resposta completa. |

## Passo 5: Enrole a chamada em um agente

A função `ask_llm` já conversa com o modelo, mas exige uma lista de mensagens e devolve um dicionário. Vamos enrolá-la em outra função, mais simples de usar: entra texto, sai texto. Essa camada fina é o nosso agente.

```text
texto  →  agent()  →  ask_llm()  →  LLM  →  texto
```

No `agent.py`, mantenha tudo até o fim da função `ask_llm`. **Apague o que vem depois** (de `mensagens = [` em diante) e cole no lugar:

```python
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
```

Execute com `python3 agent.py`. O resultado deve ser parecido com:

```text
[agent_start] Entrada: O que é um agente de IA?
[agent_end] Saída: É um programa que usa um modelo de IA para realizar tarefas.
```

| Trecho | O que faz |
|---|---|
| `SYSTEM_PROMPT` | Guarda a mensagem de sistema, que define como o modelo deve se comportar. |
| `trace(...)` | Mostra na tela o que entrou no agente e o que saiu dele. |
| `agent(message)` | Recebe um texto, monta a lista de mensagens, chama o LLM e devolve um texto. |

> **E o `async`?** A lição original usa `async def` e `await`, que permitem fazer outras tarefas enquanto a resposta não chega. Aqui fazemos uma chamada por vez, então uma função comum basta.

### Mude o comportamento sem mudar a pergunta

Troque só a mensagem de sistema e execute de novo:

```python
SYSTEM_PROMPT = "Você é um pirata. Responda em uma frase, como um pirata."
```

A pergunta é a mesma, mas a resposta muda. Escrever e ajustar essas instruções é a base da **engenharia de prompts**. Ela também ajuda a explicar por que assistentes como o ChatGPT e o Claude se comportam de formas diferentes: cada um tem suas próprias instruções, além de usar modelos diferentes.

## Passo 6: Continue a conversa

Cada chamada de `agent()` começa do zero, porque a API não guarda a conversa. Para o modelo entender uma segunda pergunta, você precisa reenviar tudo o que já foi dito:

```text
1. user:       Quantas letras 'r'...?
2. assistant:  (resposta do modelo)
3. user:       Tem certeza?
```

Como precisamos controlar a lista de mensagens, vamos chamar `ask_llm` diretamente. **Apague a última linha** do `agent.py`, `agent("O que é um agente de IA?")`, e cole no lugar:

```python
mensagens = [
    {"role": "user", "content": "Quantas letras 'r' existem na palavra 'strawberry'?"}
]

resposta1 = ask_llm(mensagens)
print("Resposta 1:", resposta1["content"])

# Guarda a resposta do modelo no histórico
mensagens.append({
    "role": "assistant",
    "content": resposta1["content"],
    "reasoning_details": resposta1.get("reasoning_details"),
})

# Acrescenta a nova pergunta
mensagens.append({"role": "user", "content": "Tem certeza? Pense com cuidado."})

# Envia a conversa inteira
resposta2 = ask_llm(mensagens)
print("Resposta 2:", resposta2["content"])
```

Execute de novo com `python3 agent.py`. Agora aparecem duas respostas, e a segunda leva em conta a primeira.

O campo `reasoning_details` contém o raciocínio do modelo. Devolvemos esse campo sem alterações para que ele continue de onde parou.

## Se algo der errado

| Erro | Causa provável | O que fazer |
|---|---|---|
| `ModuleNotFoundError: requests` | A biblioteca não foi instalada. | Repita a instalação do Passo 3. |
| `KeyError: 'OPENROUTER_API_KEY'` | A chave não foi definida neste terminal. | Repita o item 3 do Passo 3 e execute de novo no mesmo terminal. |
| `401` | A chave está errada ou expirou. | Confira a chave e defina a variável de novo. A desta aula vale só 1 dia. |
| `404` | O modelo não está disponível. | Escolha outro modelo `:free` no Passo 2. |
| `429` | Muitas chamadas em pouco tempo. | Espere um pouco e tente de novo, ou troque de modelo. |

## Pratique

1. Chame `agent()` com uma pergunta sua.
2. Crie uma nova `SYSTEM_PROMPT`, como a de um professor que explica tudo com exemplos do futebol, e faça a mesma pergunta. O que mudou?
3. No código do Passo 6, apague o primeiro `mensagens.append(...)`, o que guarda a resposta do modelo, e execute de novo. O que muda na segunda resposta? Por quê?

## Resumo

- `ask_llm` envia mensagens para o LLM; `agent` é a camada fina por cima dela: entra texto, sai texto.
- A mensagem de sistema muda o comportamento do agente para a mesma pergunta.
- A chave de API identifica você e deve ficar em segredo, em uma variável de ambiente, fora do código.
- A memória da conversa é a lista de mensagens que você reenvia a cada chamada.
