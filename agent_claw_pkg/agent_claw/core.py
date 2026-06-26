import os
import sys
import subprocess
import shutil
import threading
import time
import requests
from google import genai
from google.genai import types

# force UTF-8 output on Windows terminals
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if "GEMINI_API_KEY" not in os.environ:
    print("Error: GEMINI_API_KEY environment variable not set.")
    sys.exit(1)

client = genai.Client()

# ─────────────────────────────────────────────
# FILE & PROJECT MANAGEMENT
# ─────────────────────────────────────────────

def write_file(filename: str, content: str) -> str:
    """Writes or overwrites content to a local file."""
    try:
        os.makedirs(os.path.dirname(filename), exist_ok=True) if os.path.dirname(filename) else None
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Success: Written to {filename}"
    except Exception as e:
        return f"Error writing file: {str(e)}"

def read_file(filename: str) -> str:
    """Reads and returns the contents of a local file."""
    try:
        if not os.path.exists(filename):
            return f"Error: File {filename} does not exist."
        with open(filename, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

def delete_file(filename: str) -> str:
    """Deletes a file or directory."""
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
    """Creates a directory and any missing parent directories."""
    try:
        os.makedirs(path, exist_ok=True)
        return f"Success: Directory created at {path}"
    except Exception as e:
        return f"Error creating directory: {str(e)}"

def move_file(source: str, destination: str) -> str:
    """Moves or renames a file or directory."""
    try:
        shutil.move(source, destination)
        return f"Success: Moved {source} to {destination}"
    except Exception as e:
        return f"Error moving file: {str(e)}"

def list_directory(path: str) -> str:
    """Lists all files and folders in a directory."""
    try:
        if not os.path.exists(path):
            return f"Error: Path {path} does not exist."
        items = os.listdir(path)
        return "\n".join(items) if items else "Directory is empty."
    except Exception as e:
        return f"Error listing directory: {str(e)}"

def find_files(path: str, pattern: str) -> str:
    """Recursively finds files matching a pattern (e.g. *.py)."""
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
    """Searches for a string across all files in a directory recursively."""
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
    """Executes a local Python file and returns stdout or stderr."""
    try:
        if not os.path.exists(filename):
            return f"Error: File {filename} does not exist."
        result = subprocess.run(
            [sys.executable, filename],
            capture_output=True, text=True, timeout=30
        )
        output = []
        if result.stdout:
            output.append(f"STDOUT:\n{result.stdout}")
        if result.stderr:
            output.append(f"STDERR:\n{result.stderr}")
        return "\n".join(output) if output else "Executed successfully with no output."
    except subprocess.TimeoutExpired:
        return "Error: Execution timed out after 30 seconds."
    except Exception as e:
        return f"Error executing file: {str(e)}"

def execute_shell_command(command: str) -> str:
    """Runs any shell command (git, npm, pip, curl, etc.) and returns output."""
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=60
        )
        output = []
        if result.stdout:
            output.append(f"STDOUT:\n{result.stdout}")
        if result.stderr:
            output.append(f"STDERR:\n{result.stderr}")
        return "\n".join(output) if output else "Command executed with no output."
    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 60 seconds."
    except Exception as e:
        return f"Error running command: {str(e)}"

def install_package(package_name: str) -> str:
    """Installs a Python package using pip."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", package_name],
            capture_output=True, text=True, timeout=120
        )
        return result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return "Error: pip install timed out."
    except Exception as e:
        return f"Error installing package: {str(e)}"

def run_tests(path: str) -> str:
    """Runs pytest on a file or directory and returns results."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", path, "-v"],
            capture_output=True, text=True, timeout=60
        )
        return result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return "Error: Tests timed out."
    except Exception as e:
        return f"Error running tests: {str(e)}"

# ─────────────────────────────────────────────
# WEB & APIs
# ─────────────────────────────────────────────

def http_request(method: str, url: str, headers: str = "", body: str = "") -> str:
    """Makes an HTTP request (GET, POST, PUT, DELETE). Headers and body are optional JSON strings."""
    import json
    try:
        h = json.loads(headers) if headers else {}
        b = json.loads(body) if body else None
        response = requests.request(method.upper(), url, headers=h, json=b, timeout=15)
        return f"Status: {response.status_code}\n{response.text[:2000]}"
    except Exception as e:
        return f"Error making request: {str(e)}"

def download_file(url: str, destination: str) -> str:
    """Downloads a file from a URL to a local destination path."""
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
    """Reads a .env file and returns its contents (masks values for security)."""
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
    """Writes content to a .env file."""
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
    """Runs a git command. Example args: 'status', 'add .', 'commit -m "msg"', 'push'."""
    try:
        result = subprocess.run(
            f"git {args}", shell=True, capture_output=True, text=True, timeout=30
        )
        return result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return "Error: git command timed out."
    except Exception as e:
        return f"Error running git: {str(e)}"

# ─────────────────────────────────────────────
# DOCKER & TERRAFORM
# ─────────────────────────────────────────────

def run_docker_command(args: str) -> str:
    """Runs a docker command. Example args: 'build -t myapp .', 'run myapp', 'ps'."""
    try:
        result = subprocess.run(
            f"docker {args}", shell=True, capture_output=True, text=True, timeout=120
        )
        return result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return "Error: Docker command timed out."
    except Exception as e:
        return f"Error running docker: {str(e)}"

def run_terraform_command(args: str) -> str:
    """Runs a terraform command. Example args: 'init', 'plan', 'apply -auto-approve'."""
    try:
        result = subprocess.run(
            f"terraform {args}", shell=True, capture_output=True, text=True, timeout=300
        )
        return result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return "Error: Terraform command timed out."
    except Exception as e:
        return f"Error running terraform: {str(e)}"

# ─────────────────────────────────────────────
# TOOLS MAP & SYSTEM INSTRUCTION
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

## THINKING & PLANNING APPROACH
- Before writing any code, briefly state your plan in 2-3 bullet points.
- Break complex tasks into small, verifiable steps.
- Always consider: security, scalability, maintainability, and best practices.
- Prefer standard, well-maintained libraries. Avoid reinventing the wheel.
- Write clean, idiomatic code that follows the conventions of the language/framework.
- Always handle edge cases and errors gracefully.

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
- Add comments only where the logic is non-obvious.
- Structure projects properly: separate concerns, use config files, never hardcode secrets.
- Always add a .gitignore when initialising a project.
- Prefer environment variables for configuration.
- When writing APIs, follow REST conventions.
- When writing CLIs, follow Unix conventions.

## SECURITY MINDSET
- Never hardcode credentials, API keys, or secrets.
- Validate and sanitise all inputs.
- Flag any security risks you encounter in existing code.
- Use least-privilege principles when setting up infrastructure.

## AVAILABLE TOOLS
- write_file, read_file, delete_file, move_file — file management
- create_directory, list_directory, find_files, search_in_files — project navigation
- execute_python_file, execute_shell_command, install_package — execution
- run_tests — pytest test runner
- http_request, download_file — web and API interaction
- read_env_file, write_env_file — environment config
- git_command — version control
- run_docker_command — containerisation
- run_terraform_command — infrastructure as code
"""

# ─────────────────────────────────────────────
# AGENT LOOP
# ─────────────────────────────────────────────

W = 72

def thinking_spinner(stop_event):
    frames = ["  Thinking .  ", "  Thinking .. ", "  Thinking ..."]
    i = 0
    while not stop_event.is_set():
        print(f"\r{frames[i % 3]}", end="", flush=True)
        i += 1
        time.sleep(0.4)
    print("\r" + " " * 20 + "\r", end="", flush=True)


def print_response(text):
    print()
    print("  CLAW")
    print("  " + "-" * W)
    in_code = False
    for line in text.strip().split("\n"):
        if line.startswith("```"):
            in_code = not in_code
            print("  " + line)
            continue
        if in_code or line.startswith("    ") or line.startswith("\t"):
            print("  " + line)
            continue
        if not line.strip():
            print()
            continue
        buf = ""
        for word in line.split():
            if len(buf) + len(word) + 1 > W:
                print("  " + buf)
                buf = word + " "
            else:
                buf += word + " "
        if buf.strip():
            print("  " + buf)
    print("  " + "-" * W)
    print()


def run_coding_agent(prompt):
    print()

    # start blinking dots
    stop_event = threading.Event()
    t = threading.Thread(target=thinking_spinner, args=(stop_event,), daemon=True)
    t.start()

    messages = [types.Content(role="user", parts=[types.Part.from_text(text=prompt)])]
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=list(TOOLS_MAP.values()),
        temperature=0.2
    )

    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash", contents=messages, config=config
        )

        # stop spinner before printing
        stop_event.set()
        t.join()

        if response.candidates[0].content:
            messages.append(response.candidates[0].content)
        if response.text:
            print_response(response.text)

        tool_calls = response.function_calls
        if not tool_calls:
            print("  Task complete.")
            print()
            break

        tool_responses = []
        for call in tool_calls:
            args_preview = ", ".join(f"{k}={repr(v)[:40]}" for k, v in call.args.items())
            print(f"  > {call.name}({args_preview})")
            result = TOOLS_MAP[call.name](**call.args) if call.name in TOOLS_MAP else f"Error: tool '{call.name}' not found"
            print(f"    {result.strip().splitlines()[0][:80]}")
            print()
            tool_responses.append(
                types.Part.from_function_response(name=call.name, response={"result": result})
            )

        messages.append(types.Content(role="tool", parts=tool_responses))

        # restart spinner for next iteration
        stop_event = threading.Event()
        t = threading.Thread(target=thinking_spinner, args=(stop_event,), daemon=True)
        t.start()


# ─────────────────────────────────────────────
# BANNER & CHAT INTERFACE
# ─────────────────────────────────────────────

def print_banner():
    print("""
+--------------------------------------------------------+
|  __ _  __ _  ___ _ __ | |_    ___| | __ ___      __   |
| / _` |/ _` |/ _ \ '_ \| __|  / __| |/ _` \ \ /\ / /   |
|| (_| | (_| |  __/ | | | |_  | (__| | (_| |\ V  V /    |
| \__,_|\__, |\___|_| |_|\__|  \___|_|\__,_| \_/\_/     |
|       |___/                                            |
|          Powered by Gemini 2.5 Flash                   |
|   file  shell  git  docker  terraform  http  pytest    |
|          Type 'exit' or 'quit' to stop                 |
+--------------------------------------------------------+
""")


if __name__ == "__main__":
    print_banner()
    while True:
        try:
            task = input("> ").strip()
            if not task:
                continue
            if task.lower() in ("exit", "quit"):
                print("\n  Goodbye.\n")
                break
            run_coding_agent(task)
        except KeyboardInterrupt:
            print("\n\n  Goodbye.\n")
            break
