# AI Travel Planning System using LangGraph

A multi-agent AI application that plans a trip. LangGraph agents search for flights, hotels and weather, assess the budget, draft an itinerary and ask you to approve it before producing the final plan.

## Features

- ✈️ **Flight, hotel and weather agents**
- 💰 **Budget agent**
- 🗓️ **Itinerary agent**
- 🧭 **Supervisor** that selects which agents to run
- ✅ **Human approval** of the draft plan, with feedback
- 🧠 **Conversation memory** stored in PostgreSQL
- 🌐 **External data** from Tavily, AviationStack and OpenWeather
- 💻 **Streamlit web interface**

## Tech Stack

| Area                | Technology                                                                     |
| ------------------- | ------------------------------------------------------------------------------ |
| Agent orchestration | LangGraph, LangChain                                                           |
| LLM                 | `openai/gpt-oss-120b` on Groq                                                  |
| Memory              | PostgreSQL                                                                     |
| Web interface       | Streamlit                                                                      |
| Web search          | Tavily MCP server (remote)                                                     |
| Flight tools        | [AviationStack MCP server](https://github.com/Pradumnasaraf/aviationstack-mcp) |
| Weather tools       | `weather_mcp_server.py` (in this project)                                      |

## Prerequisites

- Ubuntu or another Debian-based Linux
- `git` and `curl`
- API keys for [Groq](https://console.groq.com), [Tavily](https://tavily.com), [AviationStack](https://aviationstack.com) and [OpenWeather](https://openweathermap.org/api)

## Installation

Run these commands from the project folder.

### 1. Install uv

```bash
sudo apt update && sudo apt install -y curl git
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
```

### 2. Create the Python environment

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
uv pip install langchain-mcp-adapters
```

### 3. Set up PostgreSQL

```bash
sudo apt install -y postgresql postgresql-client
sudo systemctl status postgresql
sudo -u postgres createuser postgres_user --createdb --pwprompt
sudo -u postgres createdb langgraph_memory -O postgres_user
```

When prompted for a password, this guide uses `postgres`. Use it for local development only.

Test the connection, then type `\q` to exit:

```bash
psql -U postgres_user -d langgraph_memory -h localhost
```

### 4. Configure environment variables

Create a `.env` file in the project folder:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
AVIATION_STACK_API_KEY=your_aviationstack_api_key
AVIATIONSTACK_API_KEY=your_aviationstack_api_key
OPENWEATHER_API_KEY=your_openweather_api_key
DATABASE_URL=postgresql://postgres_user:postgres@localhost:5432/langgraph_memory
```

Set both AviationStack variables to the same key. Do not commit `.env` to version control.

## MCP servers

You do not need to clone or start any MCP server yourself. `mcp_client.py` handles them:

- **Flights:** started with `uvx aviationstack-mcp`. It needs Python 3.13, which `uv` can download automatically, so the first run may take longer.
- **Weather:** `weather_mcp_server.py`, run with the project's Python.
- **Search:** connects to Tavily's hosted server.

## Usage

### Web app

```bash
uv run streamlit run frontend.py
```

### Terminal

```bash
uv run python main.py
```

### Example prompt

> Plan a 5-day trip from London to Paris in April, budget £900, mid-range hotels.

## Troubleshooting

| Problem | What to do |
| --- | --- |
| `... is missing. Add it to your .env file.` | Add that variable to `.env` and restart the app. |
| `expected string or bytes-like object, got 'NoneType'` | An MCP server received an empty key. Check `.env` and that `mcp_client.py` uses `require_env`. |
| Paths starting `E:\` in errors | `mcp_client.py` still has the old Windows settings. Use `uvx` and `sys.executable`. |
| Groq `413 Request too large` | The prompt exceeds your token limit. Shorten the prompt limit in `_llm_text` in `agents.py`. |
| Groq `429` rate limit | Wait a minute and try again. |
| Changes have no effect | Run `pkill -f streamlit`, then start the app again. |
