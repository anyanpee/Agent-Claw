import os
import sys


def main():
    if "GEMINI_API_KEY" not in os.environ:
        print("\n  Error: GEMINI_API_KEY environment variable not set.")
        print("  Set it with: export GEMINI_API_KEY='your-key-here'\n")
        sys.exit(1)

    from .core import print_banner, run_coding_agent
    import time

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
