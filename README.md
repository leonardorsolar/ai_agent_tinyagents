# Agentes de IA do zero com Python

Aulas em português baseadas no tutorial [A Tour of Agents](https://tinyagents.dev/), de Arun Purushothaman. Este é um material de estudo independente, não uma tradução oficial.

## O tutorial original

O A Tour of Agents ensina a construir um agente de IA em cerca de 60 linhas de Python, sem frameworks. A ideia é mostrar o que ferramentas como LangChain, CrewAI e AutoGen fazem por baixo dos panos.

São 9 lições curtas, em inglês, com cerca de 30 minutos no total. O código roda no próprio navegador, sem cadastro.

- **Site:** [tinyagents.dev](https://tinyagents.dev/)
- **Código-fonte:** [ahumblenerd/tour-of-agents](https://github.com/ahumblenerd/tour-of-agents)

## As 9 lições

Cada lição se baseia na anterior, mas você pode começar por qualquer uma. No site original, todas rodam direto no navegador.

De uma simples chamada de função até uma estrutura completa de agentes, você aprende sobre chamadas de ferramentas, memória de conversas, gerenciamento de estado, regras de proteção e autoagendamento.

| Nº | Lição (original em inglês) | Sobre o que é | Aula em português |
|---|---|---|---|
| 01 | [A Função Agente](https://tinyagents.dev/lesson/agent-function) | Cada mensagem do ChatGPT é um único HTTP POST. Isso é tudo o que um agente é. | [Aula 01](aula01/tutorial.md) |
| 02 | [Ferramentas = Dicionário](https://tinyagents.dev/lesson/tools) | Quando o ChatGPT diz "Usou o navegador", é isto que está acontecendo. | [Aula 02](aula02/tutorial.md) |
| 03 | [O Loop do Agente](https://tinyagents.dev/lesson/agent-loop) | O Claude pesquisa arquivos, depois lê, e depois pesquisa novamente. Esse é o loop. | [Aula 03](aula03/tutorial.md) |
| 04 | [Conversa = Lista de Mensagens](https://tinyagents.dev/lesson/conversation) | Por que o ChatGPT se lembra da sua última mensagem, e por que um "Novo chat" a esquece. | Ainda não disponível |
| 05 | [Estado = Dicionário](https://tinyagents.dev/lesson/state) | Como o Claude mostra "Pesquisou 5 arquivos": registro estruturado junto com o chat. | Ainda não disponível |
| 06 | [Memória entre Execuções](https://tinyagents.dev/lesson/memory) | A memória do ChatGPT sabe seu nome em diferentes conversas. Veja como. | Ainda não disponível |
| 07 | [Política = Regras de Proteção](https://tinyagents.dev/lesson/policy) | Por que o ChatGPT recusa solicitações prejudiciais. Duas barreiras, com poucas linhas cada. | Ainda não disponível |
| 08 | [Autoagendamento](https://tinyagents.dev/lesson/self-scheduling) | A pesquisa aprofundada do ChatGPT cria subtarefas sozinha. Uma fila + um orçamento. | Ainda não disponível |
| 09 | [Tudo Junto](https://tinyagents.dev/lesson/the-whole-thing) | Tudo o que o ChatGPT e o Claude fazem, reunido em cerca de 60 linhas. | Ainda não disponível |

Diferente do original, aqui o código roda no seu computador e usa um modelo gratuito do [OpenRouter](https://openrouter.ai/).

## Como executar

Você precisa de Python 3 e de uma chave de API do OpenRouter. O [passo 1 da Aula 01](aula01/tutorial.md#passo-1-crie-sua-chave-de-api) mostra como criar a chave.

Os comandos abaixo são para Linux e macOS. Veja as [diferenças no Windows](#no-windows-powershell).

### 1. Prepare o projeto

Baixe o código, crie um ambiente virtual e instale as bibliotecas:

```bash
git clone https://github.com/leonardorsolar/ai_agent_tinyagents.git
cd ai_agent_tinyagents
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install requests python-dotenv
```

### 2. Execute a Aula 01

A chave fica em uma variável de ambiente, que vale só para o terminal atual:

```bash
export OPENROUTER_API_KEY="sua-chave"
python3 aula01/agent.py
```

### 3. Execute a Aula 02

A chave fica em um arquivo. Crie o `aula02/.env` com esta linha:

```text
OPENROUTER_API_KEY=sua-chave
```

Depois, execute:

```bash
python3 aula02/agent.py
```

### 4. Execute a Aula 03

A chave também fica em um arquivo. Crie o `aula03/.env` com a mesma linha da Aula 02 e execute:

```bash
python3 aula03/agent.py
```

Ao terminar, use `deactivate` para sair do ambiente virtual.

### No Windows (PowerShell)

Use `python` no lugar de `python3` e troque estes dois comandos:

```powershell
# Ativar o ambiente virtual
.venv\Scripts\Activate.ps1

# Definir a chave da Aula 01
$env:OPENROUTER_API_KEY="sua-chave"
```

> **Atenção:** a chave funciona como uma senha. Não a escreva no código nem a envie para o GitHub.

## Arquivos da Aula 01

- [tutorial.md](aula01/tutorial.md): o passo a passo da aula.
- [llm.py](aula01/llm.py): uma chamada simples ao modelo.
- [agent.py](aula01/agent.py): a mesma chamada transformada em um agente.

## Arquivos da Aula 02

- [tutorial.md](aula02/tutorial.md): o passo a passo da aula.
- [agent.py](aula02/agent.py): o agente que usa ferramentas.

## Arquivos da Aula 03

- [tutorial.md](aula03/tutorial.md): o passo a passo da aula.
- [agent.py](aula03/agent.py): o agente que usa ferramentas em várias etapas, até concluir a tarefa.
