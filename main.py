import os
import sys
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from openai import OpenAI

app = FastAPI()

sys.path.insert(0, os.path.dirname(__file__))
from agent_claw import TOOLS_MAP, TOOLS_SCHEMA, SYSTEM_INSTRUCTION, LM_STUDIO_URL, MODEL

client = OpenAI(base_url=LM_STUDIO_URL, api_key="lm-studio")

LANG_MAP = {
    "tf": "hcl", "py": "python", "js": "javascript", "ts": "typescript",
    "sh": "bash", "yml": "yaml", "yaml": "yaml", "json": "json",
    "html": "html", "css": "css", "md": "markdown"
}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            prompt = await websocket.receive_text()
            messages = [
                {"role": "system", "content": SYSTEM_INSTRUCTION},
                {"role": "user", "content": prompt}
            ]

            for _ in range(20):
                response = client.chat.completions.create(
                    model=MODEL,
                    messages=messages,
                    tools=TOOLS_SCHEMA,
                    tool_choice="auto",
                    temperature=0.2
                )

                msg = response.choices[0].message
                msg_dict = {"role": "assistant", "content": msg.content or ""}
                if msg.tool_calls:
                    msg_dict["tool_calls"] = [
                        {"id": c.id, "type": "function", "function": {"name": c.function.name, "arguments": c.function.arguments}}
                        for c in msg.tool_calls
                    ]
                messages.append(msg_dict)

                if msg.content:
                    await websocket.send_text(msg.content)

                if not msg.tool_calls:
                    if not msg.content:
                        await websocket.send_text("✅ Done.")
                    await websocket.send_text("__DONE__")
                    break

                tool_results = []
                for call in msg.tool_calls:
                    tool_name = call.function.name
                    tool_args = json.loads(call.function.arguments)
                    await websocket.send_text(f"⚡ {tool_name}({', '.join(f'{k}={repr(v)[:30]}' for k, v in tool_args.items())})")
                    result_str = TOOLS_MAP[tool_name](**tool_args) if tool_name in TOOLS_MAP else f"Error: Tool '{tool_name}' not registered."

                    # Auto-show file contents after write_file
                    if tool_name == "write_file" and result_str.startswith("Success"):
                        filename = tool_args.get("filename", "")
                        content = tool_args.get("content", "")
                        ext = filename.rsplit(".", 1)[-1] if "." in filename else "plaintext"
                        lang = LANG_MAP.get(ext, ext)
                        await websocket.send_text(f"**`{filename}`**\n```{lang}\n{content}\n```")

                    tool_results.append({
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": result_str
                    })

                messages.extend(tool_results)

    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_text(f"__ERROR__: {str(e)}")
        except Exception:
            pass

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def index():
    return FileResponse("static/index.html")
