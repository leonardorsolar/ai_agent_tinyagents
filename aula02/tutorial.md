# Aula 02: Ferramentas são um dicionário

Um dicionário de funções. Uma linha para chamar a função certa.
https://tinyagents.dev/lesson/tools

Na [Aula 01](../aula01/tutorial.md), o agente só conversava. Agora ele vai usar ferramentas: o modelo escolhe uma função, e o seu código a executa.

**Ao final, você vai saber:**

- guardar a chave de API em um arquivo `.env`;
- guardar ferramentas em um dicionário;
- descrever essas ferramentas para o LLM;
- executar a ferramenta que o modelo pedir.

**Você vai precisar de:** Python 3 e a chave de API da Aula 01. A chave daquela aula vale só 1 dia: se expirou, [crie outra](../aula01/tutorial.md#passo-1-crie-sua-chave-de-api).

**Lição de referência:** [Tools = Dict](https://tinyagents.dev/lesson/tools) (em inglês)

## A ideia principal

O LLM não executa código. Ele só devolve um pedido, como "chame `add` com `a=10` e `b=5`". Quem executa é o seu programa.

```text
pergunta  →  LLM  →  pedido: add(a=10, b=5)  →  seu código executa  →  15
```

É o que acontece quando o ChatGPT ou o Claude pesquisa na web: o modelo pede a pesquisa, e um programa a realiza.

Nem toda pergunta precisa de ferramenta. O agente verifica se a resposta do modelo traz um pedido, no campo `tool_calls`, e segue um de dois caminhos:

```mermaid
flowchart LR
    U(Usuário) --> A(Agente)
    A --> L(LLM + ferramentas)
    L --> D{tool_calls?}
    D -->|sim| F(Executa a ferramenta)
    F --> R(Resultado)
    D -->|não| T(Resposta em texto)
```

## Passo 1: Guarde a chave em um arquivo `.env`

Na Aula 01, você definia a chave de novo a cada terminal aberto. Agora ela vai ficar em um arquivo chamado `.env`, que o programa lê sozinho.

1. Na pasta `aula02`, crie um arquivo com o nome exato `.env` (começa com ponto e não tem `.txt` no final).
2. Escreva nele uma única linha, trocando `sua-chave` pela sua chave, e salve:

```text
OPENROUTER_API_KEY=sua-chave
```

3. No terminal, dentro da pasta `aula02`, crie um **ambiente virtual**, ative-o e instale as bibliotecas. Ele é uma pasta com as bibliotecas só deste projeto.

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

Quando o ambiente está ativo, `(.venv)` aparece no começo da linha do terminal. Ao abrir outro terminal, repita só o segundo comando. A biblioteca `python-dotenv` é a que lê o arquivo `.env`.

> **Atenção:** o `.env` contém sua chave, então não o envie para o GitHub. Neste repositório, o arquivo `.gitignore` já faz o Git ignorá-lo. Em um projeto seu, crie um `.gitignore` com a linha `.env` antes do primeiro commit.

## Passo 2: Crie o dicionário de ferramentas

Na pasta `aula02`, crie o arquivo `agent.py` e cole:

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
```

Cada nome aponta para uma função: `add` soma dois números e `upper` deixa um texto em maiúsculas. `lambda` é um jeito curto de escrever uma função em uma linha.

`load_dotenv()` lê o `.env` e cria as variáveis de ambiente. Por isso, ela vem antes de `os.environ["OPENROUTER_API_KEY"]`, que busca a chave.

> **Já tinha criado o `agent.py` sem o `.env`?** Não precisa recomeçar. Acrescente só estas linhas logo depois de `import requests`:
>
> ```python
> from dotenv import load_dotenv
>
> load_dotenv()
> ```

## Passo 3: Descreva as ferramentas para o LLM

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

## Passo 4: Envie as descrições na chamada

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

## Passo 5: Execute a ferramenta pedida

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

## Passo 6: Execute

No terminal, dentro da pasta `aula02` e com o ambiente virtual ativo, rode o programa (no Windows, use `python`):

```bash
python3 agent.py
```

Não é preciso usar `export`: a chave vem do `.env`.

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

### Ao terminar, desative o ambiente virtual

No mesmo terminal, execute (o comando é igual no Linux, no macOS e no Windows):

```bash
deactivate
```

O `(.venv)` some do começo da linha, e o terminal volta a usar o Python do sistema. Nada é apagado: para usar o ambiente de novo, ative-o com o segundo comando do item 3 do Passo 1.

## Se algo der errado

| Erro | Causa provável | O que fazer |
|---|---|---|
| `ensurepip is not available` ao criar o `.venv` | Falta o `venv` no Ubuntu ou no Debian. | Execute `sudo apt install python3-venv` e repita o item 3 do Passo 1. |
| `externally-managed-environment` | O ambiente virtual não está ativo. | Ative-o com o segundo comando do item 3 do Passo 1 e instale de novo. |
| `ModuleNotFoundError: No module named 'dotenv'` | O ambiente virtual não está ativo ou falta a biblioteca. | Ative o ambiente e repita a instalação do Passo 1. O nome é `python-dotenv`, não `dotenv`. |
| `KeyError: 'OPENROUTER_API_KEY'` | O programa não encontrou a chave no `.env`. | Confira se o arquivo está salvo na pasta `aula02`, se o nome é `.env` e se `load_dotenv()` vem antes de `os.environ`. |
| `401`, mesmo com a chave certa no `.env` | O terminal ainda tem a chave antiga da Aula 01, e ela tem prioridade sobre o `.env`. | Abra um terminal novo e execute de novo. |
| `404` | O modelo não está disponível ou não aceita ferramentas. | Escolha outro modelo `:free` que aceite ferramentas (`tools`). |
| O modelo nunca pede a ferramenta | Ele preferiu responder direto. | Peça de forma clara: "Use a ferramenta add para somar 10 e 5". |

Para outros casos de `401` e para o erro `429`, veja a [tabela da Aula 01](../aula01/tutorial.md#se-algo-der-errado).

## Pratique

1. Peça ao agente: "Coloque em maiúsculas: bom dia". Qual ferramenta ele usou?
2. Crie a ferramenta `multiply`, que multiplica dois números. Lembre-se de mudar os dois lugares: `tools` e `TOOL_DEFS`.
3. Peça: "Some 10 e 5 e depois multiplique o resultado por 2". O agente chegou ao resultado final? Por quê?

## Resumo

- A chave fica no `.env`, fora do código e do Git; `load_dotenv()` a carrega.
- Ferramentas são funções guardadas em um dicionário.
- `TOOL_DEFS` conta ao modelo quais ferramentas existem e o que cada uma recebe.
- O modelo pede; o seu código executa com `tools[nome](**args)`.
- Este agente executa só uma ferramenta por pergunta e não devolve o resultado ao modelo. Na próxima lição, [O Loop do Agente](https://tinyagents.dev/lesson/agent-loop) (em inglês), ele poderá usar várias em sequência.


## **. Comparando os dois comportamentos**

**Exemplo 1 — Com utilização de ferramenta**

Usuário

Some 10 e 5

LLM identifica necessidade de ferramenta

**Tool: add(10, 5)**

Executa a função Python.

**Resultado: 15**

**Exemplo 2 — Sem utilização de ferramenta**

Usuário

O que é Python?

LLM interpreta a pergunta

**Resposta direta do LLM**

Python é uma linguagem de programação...

## **. E o que significa Reasoning?**

Você também encontrou este campo:

```
'reasoning': 'The user says "Some 10 e 5"...'
```

É um campo de raciocínio retornado pelo modelo.

Ele apresenta informações sobre a decisão do modelo, por exemplo:

- Entendeu que o usuário queria realizar uma soma.
- Identificou a ferramenta `add`.
- Preparou os argumentos `a=10` e `b=5`.

Já `reasoning_details` contém detalhes estruturados desse conteúdo.

Importante: esses campos dependem do modelo e do provedor. Não são necessários para executar o agente e não devem ser tratados como uma explicação completa ou fiel de todo o raciocínio interno do modelo.

Um **dicionário em Python** é uma estrutura utilizada para armazenar informações organizadas em pares de **chave e valor**.

Pense nele como uma agenda telefônica: você procura pelo nome (chave) e encontra o telefone (valor).

## **1. Como funciona um dicionário?**

Em Python, utilizamos `{}` para criar um dicionário.

```
pessoa = {    "nome": "Leonardo",    "idade": 49,    "profissao": "Professor"}
```

Observe:

| Chave (key)   | Valor (value) |
| ------------- | ------------- |
| `"nome"`      | `"Leonardo"`  |
| `"idade"`     | `49`          |
| `"profissao"` | `"Professor"` |

Para acessar uma informação:

```
print(pessoa["nome"])
```

Resultado:

```
Leonardo
```

## **2. O que é um dicionário de funções chamáveis?**

Agora vamos entender seu exemplo.

```
tools = {    "add": lambda a, b: a + b,    "upper": lambda text: text.upper(),}
```

Aqui temos um dicionário chamado `tools`.

Mas existe uma diferença importante: **os valores desse dicionário são funções que podem ser executadas!**

Vamos separar:

| Chave     | Função armazenada                         |
| --------- | ----------------------------------------- |
| `"add"`   | Soma dois números.                        |
| `"upper"` | Transforma um texto em letras maiúsculas. |

### **3. O que é lambda?**

`lambda` é uma maneira curta de criar uma função em Python.

Por exemplo, esta função:

```
def add(a, b):    return a + b
```

Pode ser escrita assim:

```
add = lambda a, b: a + b
```

As duas fazem a mesma operação.

Veja outro exemplo:

```
upper = lambda text: text.upper()
```

Se executarmos:

```
print(upper("olá mundo"))
```

Resultado:

```
OLÁ MUNDO
```

## **4. Como executar as funções dentro do dicionário?**

Observe:

```
tools = {    "add": lambda a, b: a + b,    "upper": lambda text: text.upper(),}resultado1 = tools["add"](10, 5)resultado2 = tools["upper"]("olá mundo")print(resultado1)print(resultado2)
```

Resultado:

```
15
OLÁ MUNDO
```

Entenda esta expressão:

```
tools["add"](10, 5)
```

Ela significa:

1. Procure no dicionário `tools` a chave `"add"`.
2. Encontre a função associada a essa chave.
3. Execute a função passando os valores `10` e `5`.
4. Receba o resultado `15`.

## **5. Como isso funciona em um agente de IA?**

Essa é a parte mais importante para seu estudo de agentes.

Imagine que você tenha estas ferramentas:

```
tools = {    "add": lambda a, b: a + b,    "upper": lambda text: text.upper(),}
```

O usuário faz uma solicitação:

**Usuário**

Some 10 e 5.

**LLM (modelo de IA)**

Identifica que precisa utilizar a ferramenta `add`.

**Dicionário&#x20;**`tools`

Localiza a função associada à chave `"add"`.

**Execução da função**

`tools["add"](10, 5)`

**Resultado**

# **15**

### **6. E o que significa função, método de classe e qualquer coisa chamável?**

O texto que você apresentou diz que diferentes tipos de objetos podem ser armazenados no dicionário, desde que possam ser executados como funções.

- **Função:** uma função criada com `def` ou `lambda`.
- **Método de classe/instância:** uma função definida dentro de uma classe e acessada por um objeto.
- **Callable (chamável):** qualquer objeto Python que pode ser executado usando parênteses `()`.

Por exemplo:

```
class Calculadora:    def somar(self, a, b):        return a + bcalc = Calculadora()tools = {    "add": lambda a, b: a + b,    "somar": calc.somar}print(tools["add"](10, 5))print(tools["somar"](20, 30))
```

Resultado:

```
15
50
```

**Para guardar na memória:**

- Dicionário é uma estrutura de dados que guarda pares de chave e valor.
- Lambda é uma maneira curta de criar funções.
- `tools` é um dicionário que organiza as ferramentas disponíveis.
- O agente de IA escolhe qual ferramenta deseja utilizar.
- O Python executa a função e devolve o resultado.

**Uma distinção importante:** o LLM não executa diretamente o código Python. Ele solicita uma ferramenta, e o seu programa Python identifica essa solicitação e executa a função correspondente.