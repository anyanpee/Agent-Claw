import os
import sys
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from google import genai
from google.genai import types
import subprocess
import shutil
import requests as http_requests

app = FastAPI()

if "GEMINI_API_KEY" not in os.environ:
    print("Error: GEMINI_API_KEY not set")
    sys.exit(1)

client = genai.Client()

# ── import all tools from agent_claw ──
sys.path.insert(0, os.path.dirname(__file__))
from agent_claw import TOOLS_MAP, SYSTEM_INSTRUCTION

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            prompt = await websocket.receive_text()
            messages = [
                types.Content(role="user", parts=[types.Part.from_text(text=prompt)])
            ]
            config = types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=list(TOOLS_MAP.values()),
                temperature=0.2
            )
            for _ in range(20):
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=messages,
                    config=config
                )
                if response.candidates[0].content:
                    messages.append(response.candidates[0].content)
                if response.text:
                    await websocket.send_text(response.text)
                tool_calls = response.function_calls
                if not tool_calls:
                    await websocket.send_text("__DONE__")
                    break
                tool_responses = []
                for call in tool_calls:
                    tool_name = call.name
                    tool_args = call.args
                    await websocket.send_text(f"⚡ {tool_name}({', '.join(f'{k}={repr(v)[:30]}' for k,v in tool_args.items())})")
                    result_str = TOOLS_MAP[tool_name](**tool_args) if tool_name in TOOLS_MAP else f"Error: Tool '{tool_name}' not registered."
                    tool_responses.append(
                        types.Part.from_function_response(
                            name=tool_name,
                            response={"result": result_str}
                        )
                    )
                messages.append(types.Content(role="tool", parts=tool_responses))
    except WebSocketDisconnect:
        pass

app.mount("/", StaticFiles(directory="static", html=True), name="static")

