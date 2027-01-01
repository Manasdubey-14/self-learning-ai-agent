# Self-Learning AI Agent

A full-stack AI agent built with Python, FastAPI, React and Ollama. The project combines tool execution, persistent memory, document understanding and an evaluation-driven learning loop to provide a more capable and context-aware AI assistant.

## Overview

The Self-Learning AI Agent is designed to go beyond basic question answering. It can identify tasks, use tools, retrieve relevant memories, evaluate execution results and store useful lessons for future interactions.

The system uses a locally hosted **Qwen 2.5 7B** model through Ollama for language generation, while SQLite provides local persistent storage for newly learned lessons.

## Features

- **AI-powered task handling:** Processes user queries and determines appropriate actions.
- **Tool integration:** Supports calculator operations and web search.
- **Document understanding:** Extracts PDF content and answers questions using relevant document excerpts.
- **Persistent memory:** Retrieves relevant existing memories and stores new lessons locally using SQLite.
- **Learning loop:** Evaluates tool execution and extracts lessons from interactions.
- **Task evaluation:** Assesses execution results to support more reliable responses.
- **Full-stack interface:** React frontend connected to a FastAPI backend.
- **Local LLM integration:** Uses Qwen 2.5 7B through Ollama for local inference.

## Architecture

```text
                 User
                   |
                   v
            React Frontend
                   |
                   v
             FastAPI Backend
                   |
                   v
             Agent / Planner
                   |
          +--------+--------+
          |        |        |
          v        v        v
       Memory    Tools    LLM
          |        |        |
          |    +---+---+    |
          |    |   |   |    |
          | Calculator |    |
          | Web Search |    |
          | PDF Reader |    |
          |            |    |
          +------ +----+----+
                 |
                 v
          Result Evaluation
                 |
                 v
          Lesson Extraction
                 |
                 v
          Local SQLite Memory
```

## Technology Stack

| Component | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, Vite |
| Language Model | Qwen 2.5 7B |
| Local LLM Runtime | Ollama |
| Memory Storage | SQLite |
| Existing Memory Integration | Mem0 |
| Document Processing | PyPDF |
| Web Search | DuckDuckGo |
| Testing | Python unittest |

## Project Structure

```text
self-learning-ai-agent/
│
├── app/
│   ├── tools/
│   │   ├── calculator.py
│   │   ├── pdf_document.py
│   │   ├── registry.py
│   │   └── web_search.py
│   │
│   ├── agent.py
│   ├── api.py
│   ├── evaluator.py
│   ├── executor.py
│   ├── learning.py
│   ├── learning_loop.py
│   ├── lesson.py
│   ├── local_memory.py
│   ├── main.py
│   ├── memory.py
│   └── response.py
│
├── data/
│   └── local_memory.db
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── index.html
│
├── tests/
│   └── test_document_qa.py
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Manasdubey-14/self-learning-ai-agent.git
cd self-learning-ai-agent
```

### 2. Create a Python virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Install and configure Ollama

Download and install Ollama:

https://ollama.com/

Pull the model:

```bash
ollama pull qwen2.5:7b
```

Make sure the Ollama service is running before starting the agent.

### 5. Configure environment variables

Create a `.env` file in the project root and configure the required credentials:

```env
MEM0_API_KEY=your_mem0_api_key
```

Do not commit your `.env` file or expose API credentials.

### 6. Start the backend

From the project root:

```bash
python -m uvicorn app.api:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 7. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local Vite URL displayed in the terminal, usually:

```text
http://localhost:5173
```

## Testing

Run the test suite from the project root:

```bash
python -m unittest discover -s tests -v
```

The current test suite covers document question answering, document extraction errors, planner behavior and tool selection.

## Learning Mechanism

The agent uses an evaluation-driven learning workflow:

1. Receives a user query.
2. Retrieves relevant memories.
3. Determines and executes an appropriate action.
4. Evaluates the execution result.
5. Extracts a useful lesson when applicable.
6. Stores the lesson in local SQLite memory.
7. Retrieves relevant lessons during future interactions.

This is a memory-based learning mechanism: it improves future behavior through stored lessons and retrieval rather than directly retraining the language model's weights.

## Future Improvements

- Semantic retrieval and improved memory ranking.
- Expanded automated testing and evaluation.
- More advanced task planning and tool selection.
- Improved learning and lesson extraction strategies.
- Additional tools and document formats.
- Better error handling and production deployment.

## Author

**Manas Dubey**  
B.Tech – Artificial Intelligence & Machine Learning  
Sandip University

- GitHub: https://github.com/Manasdubey-14
- - LinkedIn: [Connect with me](https://www.linkedin.com/in/manas-dubey-630ba636b/)

---

*Developed as a personal project to explore agentic AI, LLM applications, persistent memory, tool use and evaluation-driven learning.*
