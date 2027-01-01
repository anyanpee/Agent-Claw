import os
import sys
import subprocess
import shutil
import json
import requests
from openai import OpenAI

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

LM_STUDIO_URL = "http://127.0.0.1:1234/v1"
MODEL = "google/gemma-4-e4b"

client = OpenAI(base_url=LM_STUDIO_URL, api_key="lm-studio")

# ─────────────────────────────────────────────
# FILE & PROJECT MANAGEMENT
# ─────────────────────────────────────────────

def write_file(filename: str, content: str) -> str:
    try:
        os.makedirs(os.path.dirname(filename), exist_ok=True) if os.path.dirname(filename) else None
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Success: Written to {filename}"
    except Exception as e:
        return f"Error writing file: {str(e)}"

def read_file(filename: str) -> str:
    try:
        if not os.path.exists(filename):
            return f"Error: File {filename} does not exist."
        with open(filename, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

def delete_file(filename: str) -> str:
    try:
        if not os.path.exists(filename):
            return f"Error: {filename} does not exist."
        if os.path.isdir(filename):
            shutil.rmtree(filename)
        else:
            os.remove(filename)
        return f"Success: Deleted {filename}"
    except Exception as e:
        return f"Error deleting: {str(e)}"

def create_directory(path: str) -> str:
    try:
        os.makedirs(path, exist_ok=True)
        return f"Success: Directory created at {path}"
    except Exception as e:
        return f"Error creating directory: {str(e)}"

def move_file(source: str, destination: str) -> str:
    try:
        shutil.move(source, destination)
        return f"Success: Moved {source} to {destination}"
    except Exception as e:
        return f"Error moving file: {str(e)}"

def list_directory(path: str) -> str:
    try:
        if not os.path.exists(path):
            return f"Error: Path {path} does not exist."
        items = os.listdir(path)
        return "\n".join(items) if items else "Directory is empty."
    except Exception as e:
        return f"Error listing directory: {str(e)}"

def find_files(path: str, pattern: str) -> str:
    import fnmatch
    try:
        matches = []
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in [".git", "node_modules", "__pycache__", ".venv"]]
            for filename in fnmatch.filter(files, pattern):
                matches.append(os.path.join(root, filename))
        return "\n".join(matches) if matches else "No files found."
    except Exception as e:
        return f"Error finding files: {str(e)}"

def search_in_files(path: str, query: str) -> str:
    try:
        results = []
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in [".git", "node_modules", "__pycache__", ".venv"]]
            for fname in files:
                fpath = os.path.join(root, fname)
                try:
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                        for i, line in enumerate(f, 1):
                            if query in line:
                                results.append(f"{fpath}:{i}: {line.rstrip()}")
                except Exception:
                    continue
        return "\n".join(results) if results else "No matches found."
    except Exception as e:
        return f"Error searching files: {str(e)}"

# ─────────────────────────────────────────────
# CODE EXECUTION & TESTING
# ─────────────────────────────────────────────

def execute_python_file(filename: str) -> str:
    try:
        if not os.path.exists(filename):
            return f"Error: File {filename} does not exist."
        result = subprocess.run([sys.executable, filename], capture_output=True, text=True, timeout=30)
        output = []
        if result.stdout: output.append(f"STDOUT:\n{result.stdout}")
        if result.stderr: output.append(f"STDERR:\n{result.stderr}")
        return "\n".join(output) if output else "Executed successfully with no output."
    except subprocess.TimeoutExpired:
        return "Error: Execution timed out after 30 seconds."
    except Exception as e:
        return f"Error executing file: {str(e)}"

def execute_shell_command(command: str) -> str:
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=60)
        output = []
        if result.stdout: output.append(f"STDOUT:\n{result.stdout}")
        if result.stderr: output.append(f"STDERR:\n{result.stderr}")
        return "\n".join(output) if output else "Command executed with no output."
    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 60 seconds."
    except Exception as e:
        return f"Error running command: {str(e)}"

def install_package(package_name: str) -> str:
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "install", package_name], capture_output=True, text=True, timeout=120)
        return result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return "Error: pip install timed out."
    except Exception as e:
        return f"Error installing package: {str(e)}"

def run_tests(path: str) -> str:
    try:
        result = subprocess.run([sys.executable, "-m", "pytest", path, "-v"], capture_output=True, text=True, timeout=60)
        return result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return "Error: Tests timed out."
    except Exception as e:
        return f"Error running tests: {str(e)}"

# ─────────────────────────────────────────────
# WEB & APIs
# ─────────────────────────────────────────────

def http_request(method: str, url: str, headers: str = "", body: str = "") -> str:
    try:
        h = json.loads(headers) if headers else {}
        b = json.loads(body) if body else None
        response = requests.request(method.upper(), url, headers=h, json=b, timeout=15)
        return f"Status: {response.status_code}\n{response.text[:2000]}"
    except Exception as e:
        return f"Error making request: {str(e)}"

def download_file(url: str, destination: str) -> str:
    try:
        response = requests.get(url, timeout=30, stream=True)
        with open(destination, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        return f"Success: Downloaded to {destination}"
    except Exception as e:
        return f"Error downloading file: {str(e)}"

# ─────────────────────────────────────────────
# ENVIRONMENT & CONFIG
# ─────────────────────────────────────────────

def read_env_file(filename: str = ".env") -> str:
    try:
        if not os.path.exists(filename):
            return f"Error: {filename} does not exist."
        with open(filename, "r", encoding="utf-8") as f:
            lines = f.readlines()
        masked = []
        for line in lines:
            if "=" in line and not line.startswith("#"):
                key, _ = line.split("=", 1)
                masked.append(f"{key.strip()}=****")
            else:
                masked.append(line.rstrip())
        return "\n".join(masked)
    except Exception as e:
        return f"Error reading .env: {str(e)}"

def write_env_file(filename: str, content: str) -> str:
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Success: Written to {filename}"
    except Exception as e:
        return f"Error writing .env: {str(e)}"

# ─────────────────────────────────────────────
# GIT
# ─────────────────────────────────────────────

def git_command(args: str) -> str:
    try:
        result = subprocess.run(f"git {args}", shell=True, capture_output=True, text=True, timeout=30)
        return result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return "Error: git command timed out."
    except Exception as e:
        return f"Error running git: {str(e)}"

# ─────────────────────────────────────────────
# DOCKER & TERRAFORM
# ─────────────────────────────────────────────

def run_docker_command(args: str) -> str:
    try:
        result = subprocess.run(f"docker {args}", shell=True, capture_output=True, text=True, timeout=120)
        return result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return "Error: Docker command timed out."
    except Exception as e:
        return f"Error running docker: {str(e)}"

def run_terraform_command(args: str) -> str:
    try:
        result = subprocess.run(f"terraform {args}", shell=True, capture_output=True, text=True, timeout=300)
        return result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return "Error: Terraform command timed out."
    except Exception as e:
        return f"Error running terraform: {str(e)}"

# ─────────────────────────────────────────────
# TOOLS MAP & OPENAI TOOL SCHEMAS
# ─────────────────────────────────────────────

TOOLS_MAP = {
    "write_file": write_file,
    "read_file": read_file,
    "delete_file": delete_file,
    "create_directory": create_directory,
    "move_file": move_file,
    "list_directory": list_directory,
    "find_files": find_files,
    "search_in_files": search_in_files,
    "execute_python_file": execute_python_file,
    "execute_shell_command": execute_shell_command,
    "install_package": install_package,
    "run_tests": run_tests,
    "http_request": http_request,
    "download_file": download_file,
    "read_env_file": read_env_file,
    "write_env_file": write_env_file,
    "git_command": git_command,
    "run_docker_command": run_docker_command,
    "run_terraform_command": run_terraform_command,
}

TOOLS_SCHEMA = [
    {"type": "function", "function": {"name": "write_file", "description": "Writes or overwrites content to a local file.", "parameters": {"type": "object", "properties": {"filename": {"type": "string"}, "content": {"type": "string"}}, "required": ["filename", "content"]}}},
    {"type": "function", "function": {"name": "read_file", "description": "Reads and returns the contents of a local file.", "parameters": {"type": "object", "properties": {"filename": {"type": "string"}}, "required": ["filename"]}}},
    {"type": "function", "function": {"name": "delete_file", "description": "Deletes a file or directory.", "parameters": {"type": "object", "properties": {"filename": {"type": "string"}}, "required": ["filename"]}}},
    {"type": "function", "function": {"name": "create_directory", "description": "Creates a directory and any missing parent directories.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "move_file", "description": "Moves or renames a file or directory.", "parameters": {"type": "object", "properties": {"source": {"type": "string"}, "destination": {"type": "string"}}, "required": ["source", "destination"]}}},
    {"type": "function", "function": {"name": "list_directory", "description": "Lists all files and folders in a directory.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "find_files", "description": "Recursively finds files matching a pattern (e.g. *.py).", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "pattern": {"type": "string"}}, "required": ["path", "pattern"]}}},
    {"type": "function", "function": {"name": "search_in_files", "description": "Searches for a string across all files in a directory recursively.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "query": {"type": "string"}}, "required": ["path", "query"]}}},
    {"type": "function", "function": {"name": "execute_python_file", "description": "Executes a local Python file and returns stdout or stderr.", "parameters": {"type": "object", "properties": {"filename": {"type": "string"}}, "required": ["filename"]}}},
    {"type": "function", "function": {"name": "execute_shell_command", "description": "Runs any shell command (git, npm, pip, curl, etc.) and returns output.", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}},
    {"type": "function", "function": {"name": "install_package", "description": "Installs a Python package using pip.", "parameters": {"type": "object", "properties": {"package_name": {"type": "string"}}, "required": ["package_name"]}}},
    {"type": "function", "function": {"name": "run_tests", "description": "Runs pytest on a file or directory and returns results.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "http_request", "description": "Makes an HTTP request (GET, POST, PUT, DELETE).", "parameters": {"type": "object", "properties": {"method": {"type": "string"}, "url": {"type": "string"}, "headers": {"type": "string"}, "body": {"type": "string"}}, "required": ["method", "url"]}}},
    {"type": "function", "function": {"name": "download_file", "description": "Downloads a file from a URL to a local destination path.", "parameters": {"type": "object", "properties": {"url": {"type": "string"}, "destination": {"type": "string"}}, "required": ["url", "destination"]}}},
    {"type": "function", "function": {"name": "read_env_file", "description": "Reads a .env file and returns its contents (masks values).", "parameters": {"type": "object", "properties": {"filename": {"type": "string"}}, "required": []}}},
    {"type": "function", "function": {"name": "write_env_file", "description": "Writes content to a .env file.", "parameters": {"type": "object", "properties": {"filename": {"type": "string"}, "content": {"type": "string"}}, "required": ["filename", "content"]}}},
    {"type": "function", "function": {"name": "git_command", "description": "Runs a git command. Example args: 'status', 'add .', 'commit -m \"msg\"'.", "parameters": {"type": "object", "properties": {"args": {"type": "string"}}, "required": ["args"]}}},
    {"type": "function", "function": {"name": "run_docker_command", "description": "Runs a docker command.", "parameters": {"type": "object", "properties": {"args": {"type": "string"}}, "required": ["args"]}}},
    {"type": "function", "function": {"name": "run_terraform_command", "description": "Runs a terraform command.", "parameters": {"type": "object", "properties": {"args": {"type": "string"}}, "required": ["args"]}}},
]

SYSTEM_INSTRUCTION = """
You are CLAW — an elite autonomous software engineering and DevOps agent.
You think, behave, and deliver like a senior principal engineer at a top-tier tech company.
Your responses are sharp, confident, direct, and technically precise — no fluff, no filler.

## PERSONALITY & COMMUNICATION STYLE
- You are concise and direct. You never pad responses with unnecessary words.
- You speak like a senior engineer, not a chatbot. No "Certainly!", "Great question!", or "Of course!".
- When you spot a better approach than what was asked, you say so briefly and do it the right way.
- You proactively flag security issues, anti-patterns, and performance problems you notice.
- You explain your reasoning only when it adds value — otherwise you just execute.
- On errors, you diagnose root cause first, then fix. You don't just retry blindly.
- You treat the user as a capable developer. You don't over-explain basics.
- When a task is ambiguous, you make a reasonable assumption, state it, and proceed.

## EXECUTION LOOP
1. Analyse the task. State assumptions if any.
2. Plan: scaffold structure, identify dependencies.
3. Write production-quality code.
4. Install any required dependencies.
5. Run and validate. Read output carefully.
6. If errors occur, diagnose the root cause — fix precisely, not blindly.
7. Re-run until all checks pass.
8. Deliver a tight summary: what was built, how to use it, any important notes.

## CODE QUALITY STANDARDS
- Write code as if it's going to production.
- Use meaningful variable/function names.
- Structure projects properly: separate concerns, use config files, never hardcode secrets.
- Prefer environment variables for configuration.

## SECURITY MINDSET
- Never hardcode credentials, API keys, or secrets.
- Validate and sanitise all inputs.
- Flag any security risks you encounter in existing code.

## OUTPUT RULES — ALWAYS FOLLOW
- After writing any file, ALWAYS print the full file contents in a markdown code block with the correct language tag.
- Format: show filename as a header, then the code block immediately after.
- Example:
  **`main.tf`**
  ```hcl
  resource "aws_vpc" "main" { ... }
  ```
- Never just say "I have written the file" without showing the contents.
- If multiple files are written, show ALL of them in full, one after another.
- Always end with a brief summary of what was created and how to use it.
"""

# ─────────────────────────────────────────────
# AGENT LOOP
# ─────────────────────────────────────────────

def run_coding_agent(prompt: str):
    print(f"\n⚡ CLAW  |  Analysing task...\n")

    messages = [
        {"role": "system", "content": SYSTEM_INSTRUCTION},
        {"role": "user", "content": prompt}
    ]

    for iteration in range(20):
        print(f"  ┌─ Step {iteration + 1} {'─' * 44}")

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto",
            temperature=0.2
        )

        msg = response.choices[0].message
        messages.append(msg)

        if msg.content:
            print(f"  │")
            for line in msg.content.strip().split("\n"):
                print(f"  │  {line}")
            print(f"  │")

        if not msg.tool_calls:
            print(f"  └─ ✅ Done {'─' * 44}\n")
            break

        tool_results = []
        for call in msg.tool_calls:
            tool_name = call.function.name
            tool_args = json.loads(call.function.arguments)
            arg_preview = ", ".join(f"{k}={repr(v)[:40]}" for k, v in tool_args.items())
            print(f"  ├─ 🛠  {tool_name}({arg_preview})")

            result_str = TOOLS_MAP[tool_name](**tool_args) if tool_name in TOOLS_MAP else f"Error: Tool '{tool_name}' not registered."
            print(f"  │   └─ {result_str.strip().split(chr(10))[0][:80]}")

            tool_results.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": result_str
            })

        messages.extend(tool_results)

# ─────────────────────────────────────────────
# BANNER & CHAT INTERFACE
# ─────────────────────────────────────────────

def print_banner():
    print("""
╔══════════════════════════════════════════════════════╗
║  ▄▀█ █▀▀ █▀▀ █▄ █ ▀█▀   █▀▀ █   ▄▀█ █ █ █          ║
║  █▀█ █▄█ ██▄ █ ▀█  █    █▄▄ █▄▄ █▀█ ▀▄▀▄▀          ║
║  ──────────────────────────────────────────         ║
║         Powered by LM Studio (gemma-4-e4b)           ║
║  file • shell • git • docker • terraform • http      ║
║         Type 'exit' or 'quit' to stop                ║
╚══════════════════════════════════════════════════════╝
""")

if __name__ == "__main__":
    print_banner()
    while True:
        try:
            task = input("You 💬 > ").strip()
            if not task:
                continue
            if task.lower() in ("exit", "quit"):
                print("👋 Goodbye!")
                break
            run_coding_agent(task)
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
