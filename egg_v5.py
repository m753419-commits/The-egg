"""
Egg Growth Simulation (v5 - Complete Version)
Core Mechanisms:
- Neural network simulation + Hebbian learning + Use-it-or-lose-it
- Curiosity-driven learning priority
- Energy system (fluctuation, decay, praise boost)
- Sleep & dream memory replay
- Skill proficiency + forget mechanism
- LLM brain via Ollama (qwen2.5:3b)
- Agent Loop: file & command control
- Queen agent: auto task decomposition

Requirements:
1. ollama serve
2. ollama pull qwen2.5:3b
3. python egg_v5.py
"""

import random
import math
import json
import os
import requests
import subprocess
from datetime import datetime

# ==================== Config ====================
OLLAMA_GENERATE_URL = "http://localhost:11434/api/generate"
OLLAMA_CHAT_URL     = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:3b"

# ==================== LLM ====================
def ask_llm(prompt, stream=False, use_chat=False):
    url = OLLAMA_CHAT_URL if use_chat else OLLAMA_GENERATE_URL
    payload = {
        "model": MODEL,
        "stream": stream,
        "options": {"temperature": 0.3}
    }
    if use_chat:
        payload["messages"] = [{"role": "user", "content": prompt}]
    else:
        payload["prompt"] = prompt

    try:
        res = requests.post(url, json=payload, stream=stream, timeout=60)
        res.raise_for_status()
        if stream:
            full_response = ""
            for line in res.iter_lines():
                if line:
                    data = json.loads(line)
                    if "message" in data and "content" in data["message"]:
                        content = data["message"]["content"]
                        print(content, end="", flush=True)
                        full_response += content
                    elif "response" in data:
                        print(data["response"], end="", flush=True)
                        full_response += data["response"]
                    if data.get("done"):
                        print()
                        break
            return full_response
        else:
            if use_chat:
                return res.json()["message"]["content"]
            else:
                return res.json().get("response", "")
    except Exception as e:
        return f"LLM call failed: {str(e)}"

# ==================== Tools ====================
def read_file(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Read failed: {str(e)}"

def write_file(path, content):
    try:
        dir_name = os.path.dirname(path)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return "Write successful"
    except Exception as e:
        return f"Write failed: {str(e)}"

def run_command(cmd):
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        return f"stdout:\n{result.stdout}\nstderr:\n{result.​​​​​​​​​​​​​​​​
