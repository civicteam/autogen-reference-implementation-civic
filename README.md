# AutoGen + Civic MCP Hub

Connect [AutoGen](https://microsoft.github.io/autogen/) agents to [Civic's MCP Hub](https://docs.civic.com/civic/recipes/autogen) — giving your agents access to 85 MCP servers with built-in guardrails, audit trails, and instant revocation.

## Prerequisites

- Python 3.10+
- A Civic account with a Hub token — sign up at [nexus.civic.com](https://nexus.civic.com)
- An Anthropic API key

## Setup

```bash
git clone https://github.com/titus-civic/autogen-reference-implementation-civic
cd autogen-reference-implementation-civic

cp .env.example .env
# Edit .env and fill in CIVIC_TOKEN and ANTHROPIC_API_KEY

pip install -e .
```

## Run

**Single query (main.py):**

```bash
python main.py
```

The agent connects to Civic's MCP Hub, loads all available tools, and responds to a query.

**Chat UI (chat.py):**

```bash
uvicorn chat:app --reload
```

Open [http://localhost:8000](http://localhost:8000) for a browser-based chat interface.

## Key implementation notes

**Use `mcp_server_tools()` to load tools**

Load tools from Civic's MCP Hub using the `mcp_server_tools()` function with `StreamableHttpServerParams`:

```python
from autogen_ext.tools.mcp import mcp_server_tools, StreamableHttpServerParams

server_params = StreamableHttpServerParams(
    url=os.environ["CIVIC_URL"],
    headers={"Authorization": f"Bearer {os.environ['CIVIC_TOKEN']}"},
)
tools = await mcp_server_tools(server_params)
```

**`AnthropicChatCompletionClient` for Anthropic models**

```python
from autogen_ext.models.anthropic import AnthropicChatCompletionClient

model_client = AnthropicChatCompletionClient(model="claude-sonnet-4-6")
```

**`AssistantAgent` with tools**

```python
from autogen_agentchat.agents import AssistantAgent

agent = AssistantAgent(
    name="civic_assistant",
    model_client=model_client,
    tools=tools,
    system_message="You are a helpful assistant.",
)
response = await agent.run(task="Your message here")
print(response.messages[-1].content)
```

## Note on AutoGen / Semantic Kernel merger

Microsoft announced the AutoGen and Semantic Kernel teams are merging (targeted Q1 2026). The `autogen-agentchat` and `autogen-ext` packages are expected to continue as the unified agentic layer. Monitor [AutoGen releases](https://github.com/microsoft/autogen/releases) for any API changes following the merger.

## Environment variables

| Variable | Description |
|---|---|
| `CIVIC_TOKEN` | Your Civic Hub token (from nexus.civic.com) |
| `CIVIC_URL` | MCP Hub endpoint (default: `https://nexus.civic.com/hub/mcp`) |
| `ANTHROPIC_API_KEY` | Your Anthropic API key |

## Learn more

- [Civic + AutoGen integration docs](https://docs.civic.com/civic/recipes/autogen)
- [Civic MCP Hub overview](https://docs.civic.com)
- [AutoGen documentation](https://microsoft.github.io/autogen/)
