# Agent CLAW

An elite autonomous coding and DevOps agent powered by Google Gemini 2.5 Flash.
Built to think, plan, write, execute, and fix code — all on its own.

---

## Install via pip

```bash
pip install agentclaw-anyanpee
```

## Quick Start

Get a free Gemini API key at https://aistudio.google.com then:

```bash
# Mac/Linux/Git Bash
export GEMINI_API_KEY="your-key-here"
agent

# Windows PowerShell
$env:GEMINI_API_KEY="your-key-here"
agent
```

---

## What it does

Give CLAW a task in plain English. It will:

1. Analyse and plan the implementation
2. Scaffold the project structure
3. Write production-quality code
4. Install any required dependencies
5. Execute and test the code
6. Fix errors autonomously and re-run until everything passes
7. Deliver a summary of what was built

---

## Tools

| Category | Tool | Description |
|---|---|---|
| Files | `write_file` | Write or overwrite files |
| Files | `read_file` | Read file contents |
| Files | `delete_file` | Delete files or directories |
| Files | `move_file` | Move or rename files |
| Project | `create_directory` | Scaffold directories |
| Project | `list_directory` | List folder contents |
| Project | `find_files` | Find files by pattern |
| Project | `search_in_files` | Search text across files |
| Execution | `execute_python_file` | Run Python scripts |
| Execution | `execute_shell_command` | Run any shell command |
| Execution | `install_package` | pip install packages |
| Execution | `run_tests` | Run pytest suites |
| Web | `http_request` | Make HTTP requests |
| Web | `download_file` | Download files from URLs |
| Config | `read_env_file` | Read .env files |
| Config | `write_env_file` | Write .env files |
| Git | `git_command` | Run any git operation |
| DevOps | `run_docker_command` | Build and run containers |
| DevOps | `run_terraform_command` | Provision infrastructure |

---

## Web UI

CLAW also ships with a FastAPI + WebSocket web interface.

### Run locally

```bash
git clone https://github.com/anyanpee/Agent-Claw.git
cd Agent-Claw
pip install -r requirements.txt
GEMINI_API_KEY="your-key-here" uvicorn main:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000` in your browser.

### Deploy to EC2

```bash
# SSH into your server
ssh -i your-key.pem ec2-user@your-ec2-ip

# Clone and run
git clone https://github.com/anyanpee/Agent-Claw.git
cd Agent-Claw
pip install google-genai requests fastapi uvicorn
export GEMINI_API_KEY="your-key-here"
uvicorn main:app --host 0.0.0.0 --port 8000
```

---

## Mobile App

The web UI can be wrapped into a native Android/iOS app using Capacitor.

```bash
git clone -b mobile https://github.com/anyanpee/Agent-Claw.git agent-claw-mobile
cd agent-claw-mobile
npm install
npx cap sync android
npx cap open android
```

Build the APK in Android Studio.

---

## PowerShell shortcut

Add this to your PowerShell profile (`notepad $PROFILE`):

```powershell
$env:GEMINI_API_KEY="your-key-here"
function agent { python C:\path\to\agent_claw.py }
```

---

## Project Structure

```
Agent-Claw/
├── agent_claw.py        # Core agent with all 19 tools
├── main.py              # FastAPI + WebSocket server
├── static/
│   └── index.html       # Futuristic web chat UI
├── agent_claw_pkg/      # PyPI package
│   ├── pyproject.toml
│   └── agent_claw/
│       ├── cli.py       # Terminal entry point
│       └── core.py      # Agent core
└── README.md
```

---

## Requirements

- Python 3.9+
- Gemini API key (free at https://aistudio.google.com)

---

## PyPI

```bash
pip install agentclaw-anyanpee
```

https://pypi.org/project/agentclaw-anyanpee/

---

## License

MIT
