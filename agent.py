import sys

print("This is a helper shim. To run the agent, execute `agent_claw.py` directly.")
print("")
print("Example (PowerShell):")
print("  $env:GEMINI_API_KEY=\"YOUR_KEY_HERE\"")
print("  python agent_claw.py")
print("")
print("`agent_claw.py` performs an environment check for `GEMINI_API_KEY` at startup.")
sys.exit(0)
