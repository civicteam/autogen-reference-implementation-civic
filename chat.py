import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.tools.mcp import mcp_server_tools, StreamableHttpServerParams
from autogen_ext.models.anthropic import AnthropicChatCompletionClient

load_dotenv()

CIVIC_URL = os.environ.get("CIVIC_URL", "https://nexus.civic.com/hub/mcp")
CIVIC_TOKEN = os.environ["CIVIC_TOKEN"]
app = FastAPI()

HTML = """<!DOCTYPE html><html><head><title>AutoGen + Civic</title>
<style>body{font-family:system-ui;max-width:800px;margin:40px auto;padding:0 20px;background:#f5f5f5}#chat{background:white;border-radius:8px;padding:20px;min-height:400px;margin-bottom:16px;overflow-y:auto}.msg{margin:8px 0;padding:8px 12px;border-radius:6px}.user{background:#e3f2fd;text-align:right}.assistant{background:#f3e5f5}#input-row{display:flex;gap:8px}#input{flex:1;padding:10px;border:1px solid #ddd;border-radius:6px;font-size:14px}button{padding:10px 20px;background:#6366f1;color:white;border:none;border-radius:6px;cursor:pointer}</style>
</head><body><h2>AutoGen + Civic MCP Hub</h2><div id="chat"></div>
<div id="input-row"><input id="input" placeholder="Ask something..." onkeydown="if(event.key==='Enter')send()"><button onclick="send()">Send</button></div>
<script>async function send(){const i=document.getElementById('input'),c=document.getElementById('chat'),m=i.value.trim();if(!m)return;i.value='';c.innerHTML+=`<div class="msg user">${m}</div>`;const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:m})});const d=await r.json();c.innerHTML+=`<div class="msg assistant">${d.response}</div>`;c.scrollTop=c.scrollHeight;}</script>
</body></html>"""

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat(req: ChatRequest):
    server_params = StreamableHttpServerParams(url=CIVIC_URL, headers={"Authorization": f"Bearer {CIVIC_TOKEN}"})
    tools = await mcp_server_tools(server_params)
    model_client = AnthropicChatCompletionClient(model="claude-sonnet-4-6")
    agent = AssistantAgent(name="civic_assistant", model_client=model_client, tools=tools, system_message="You are a helpful assistant.")
    response = await agent.run(task=req.message)
    return {"response": response.messages[-1].content}

@app.get("/")
async def root():
    return HTMLResponse(HTML)
