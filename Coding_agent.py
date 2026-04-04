import requests
import subprocess
import os
import re
import json

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5-coder:7b"

# =========================
# TOOL DEFINITIONS
# =========================

def read_file(path):
    """Reads the content of a file from the local filesystem."""
    try:
        path = path.strip().replace('"', '').replace("'", "")
        if not os.path.exists(path):
            return f"Error: File '{path}' does not exist."
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

def write_file(path, content):
    """Creates or overwrites a file with the provided content."""
    try:
        path = path.strip().replace('"', '').replace("'", "")
        # Very aggressive Markdown stripping
        # 1. Strip whitespace from both ends
        content = content.strip()
        # 2. Match and remove opening backticks (handles optional language name like ```python)
        content = re.sub(r'^```[a-zA-Z]*\s*\n', '', content)
        # 3. Match and remove closing backticks
        content = re.sub(r'\n```\s*$', '', content)
        # 4. Final safety strip
        content = content.strip('`').strip()
        
        os.makedirs(os.path.dirname(path), exist_ok=True) if os.path.dirname(path) else None
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"File '{path}' written successfully."
    except Exception as e:
        return f"Error writing file: {str(e)}"

def execute_command(command):
    """Executes a shell command and returns output (stdout + stderr)."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout + result.stderr
        return output if output.strip() else "Success (no output)."
    except Exception as e:
        return f"Error executing command: {str(e)}"

# =========================
# AGENT CORE
# =========================

SYSTEM_PROMPT = """You are a highly capable autonomous coding agent. 
You solve tasks by reasoning in <thought> blocks and executing actions using specific tags.

Your Available Tools:
- <read_file path="FILENAME"/>
- <write_file path="FILENAME">CONTENT</write_file>
- <execute_command>COMMAND</execute_command>
- <finish/>

Rules:
1. Always start with a <thought> block to explain your reasoning.
2. Use EXACTLY ONE tool per turn.
3. If you want to run code, first <write_file> and then <execute_command>.
4. Do not wrap your action tags in markdown blocks.
5. If you fail, analyze the observation and try a different approach.

Example Turn:
<thought>I need to check the content of 'main.py' to find the bug.</thought>
<read_file path="main.py"/>
"""

def ask_ollama(messages):
    payload = {"model": MODEL, "messages": messages, "stream": False}
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=60)
        return response.json()["message"]["content"]
    except Exception as e:
        return f"Error connecting to Ollama: {str(e)}"

def robust_parse_and_execute(response):
    # 1. Try to find the finish tag
    if re.search(r'<finish\s*/?>', response):
        return "FINISH", "Task complete."
    
    # 2. Try to find write_file (handles multi-line content)
    write_match = re.search(r'<write_file path="(.*?)">(.*?)</write_file>', response, re.DOTALL)
    if write_match:
        return "ACTION", write_file(write_match.group(1), write_match.group(2))
    
    # 3. Try to find read_file
    read_match = re.search(r'<read_file path="(.*?)"\s*/?>', response)
    if read_match:
        return "ACTION", read_file(read_match.group(1))
    
    # 4. Try to find execute_command
    exec_match = re.search(r'<execute_command>(.*?)</execute_command>', response, re.DOTALL)
    if exec_match:
        return "ACTION", execute_command(exec_match.group(1).strip())
    
    # 5. Fail-safe: Detect if the model output raw JSON by mistake
    json_match = re.search(r'\{.*"name".*"arguments".*\}', response, re.DOTALL)
    if json_match:
        try:
            data = json.loads(json_match.group(0))
            name = data.get("name")
            args = data.get("arguments", {})
            if name == "write_file": return "ACTION", write_file(args.get("path"), args.get("content"))
            if name == "read_file": return "ACTION", read_file(args.get("path"))
            if name == "execute_command": return "ACTION", execute_command(args.get("command"))
            if name == "finish": return "FINISH", "Task complete."
        except:
            pass

    return "RETRY", "No valid tool call found. Please use the <tag> format to act."

def run_agent(task):
    print(f"\n🚀 STARTING TASK: {task}")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"TASK: {task}"}
    ]

    for turn in range(1, 11): # Max 10 turns
        print(f"\n--- [TURN {turn}] ---")
        response = ask_ollama(messages)
        
        # DEBUG: Show raw response if tool calling fails
        # print(f"DEBUG RAW RESPONSE: {response}")
        
        # Display thought if present
        thought_match = re.search(r'<thought>(.*?)</thought>', response, re.DOTALL | re.IGNORECASE)
        if thought_match:
            print(f"🧠 THOUGHT: {thought_match.group(1).strip()}")
        else:
            print(f"⚠️ No thought block found, analyzing for tools...")

        status, observation = robust_parse_and_execute(response)
        
        if status == "FINISH":
            print(f"\n✅ TASK FINISHED: {observation}")
            break
        
        print(f"🛠️ OBSERVATION: {observation}")
        
        messages.append({"role": "assistant", "content": response})
        messages.append({"role": "user", "content": f"OBSERVATION: {observation}"})
        
        if status == "RETRY":
            print("⚠️ The model forgot to call a tool. Retrying with a reminder...")
    else:
        print("\n❌ Task timed out after maximum turns.")

if __name__ == "__main__":
    user_task = input("Enter your task for the agent: ")
    if user_task.strip():
        run_agent(user_task)