#!/bin/bash

echo "⚡ Starting Agent Claw..."

# Check LM Studio is running
if ! curl -s http://127.0.0.1:1234/v1/models > /dev/null 2>&1; then
  echo "❌ LM Studio is not running. Please start LM Studio and load a model first."
  exit 1
fi

echo "✅ LM Studio detected"

# Install dependencies if missing
python3 -m pip install -q openai fastapi uvicorn requests

# Start the web server
echo "🌐 Opening http://127.0.0.1:8080"
open http://127.0.0.1:8080
python3 -m uvicorn main:app --port 8080
