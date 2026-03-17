import os
import asyncio
from dotenv import load_dotenv
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.tools.mcp import mcp_server_tools, StreamableHttpServerParams
from autogen_ext.models.anthropic import AnthropicChatCompletionClient

load_dotenv()

async def main():
    server_params = StreamableHttpServerParams(
        url=os.environ.get("CIVIC_URL", "https://nexus.civic.com/hub/mcp"),
        headers={"Authorization": f"Bearer {os.environ['CIVIC_TOKEN']}"},
    )
    tools = await mcp_server_tools(server_params)
    print(f"Loaded {len(tools)} tools from Civic")

    model_client = AnthropicChatCompletionClient(model="claude-sonnet-4-6")
    agent = AssistantAgent(
        name="civic_assistant",
        model_client=model_client,
        tools=tools,
        system_message="You are a helpful assistant with access to external tools through Civic.",
    )
    response = await agent.run(task="What tools do you have? List the categories briefly. Do not use any tools.")
    print(response.messages[-1].content)

if __name__ == "__main__":
    asyncio.run(main())
