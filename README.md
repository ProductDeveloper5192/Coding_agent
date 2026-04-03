# Local Autonomous Coding Agent (ReAct)

This project implements an autonomous coding assistant that runs 100% locally using **Python**, **Ollama**, and **Qwen 2.5 Coder**. 

## 🚀 Key Features

- **Robust ReAct Architecture**: Instead of just sending a prompt and getting code, the agent uses a **Reason + Act** loop to solve complex tasks autonomously.
- **Tool-Calling Capability**: The agent has the power to:
  - `read_file`: Inspect your code for context.
  - `write_file`: Generate new features or fix bugs (with markdown fail-safes).
  - `execute_command`: Run tests and verify results via terminal.
- **Fail-Safe Parsing**: Handles model output, including Markdown code blocks and raw JSON, for maximum reliability.
- **Turn-by-Turn Logging**: See every "Thought," "Action," and "Observation" in real-time.

## 🛠️ Prerequisites

1.  **Python 3.10+**: Ensure Python is installed on your system.
2.  **Ollama**: Install it from [ollama.com](https://ollama.com).
3.  **Local Model**: Pull the coding model by running:
    ```powershell
    ollama pull qwen2.5-coder:7b
    ```

## 📦 Installation

1.  **Clone the project** or download the files.
2.  **Create a virtual environment** (optional but recommended):
    ```powershell
    python -m venv venv
    .\venv\Scripts\activate
    ```
3.  **Install dependencies**:
    ```powershell
    pip install -r requirements.txt
    ```

## 🎮 How to Run

1.  Start the agent:
    ```powershell
    python Coding_agent.py
    ```
2.  When prompted, enter your task. For example:
    - *"Create a Python script named sum_list.py that sums [1, 2, 3, 4, 5], run it, and show results."*
    - *"Review all the files in this folder and find any duplicates."*

## 🧠 Architecture Overview

The agent works by following a loop:
1.  **Thought**: Analyzes the request and makes a plan.
2.  **Action**: Executes exactly one tool (Read/Write/Exec).
3.  **Observation**: Receives the system result.
4.  **Reflection**: Decides if the task is complete or if it needs to fix something and repeat.

---
**Build your local AI empire with zero latency and 100% data privacy!** 🚀
