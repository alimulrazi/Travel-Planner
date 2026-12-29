# AI Travel Planning System using LangGraph

A multi-agent AI application that plans a complete trip. Four agents, built with LangGraph, search for flights and hotels, build an itinerary and combine the results into one response.

## Features

- ✈️ **Flight Search Agent**
- 🏨 **Hotel Search Agent**
- 🗓️ **Itinerary Planning Agent**
- 🤖 **Final Response Agent**
- 🧠 **Conversation memory** stored in PostgreSQL
- 🌐 **Real-time data** from Tavily and AviationStack
- 💻 **Streamlit web interface**

## Tech Stack

| Area                | Technology                                                                     |
| ------------------- | ------------------------------------------------------------------------------ |
| Agent orchestration | LangGraph, LangChain                                                           |
| LLM                 | `openai/gpt-oss-120b` on Groq                                                  |
| Memory              | PostgreSQL                                                                     |
| Web interface       | Streamlit                                                                      |
| External services   | Tavily API, AviationStack API                                                  |
| Flight tools        | [AviationStack MCP server](https://github.com/Pradumnasaraf/aviationstack-mcp) |

## How It Works

1. The Flight Agent searches for flights.
2. The Hotel Agent searches for hotels.
3. The Itinerary Agent creates the travel plan.
4. The Final Agent combines everything into one response.
5. PostgreSQL stores the conversation memory.

## Prerequisites

- Ubuntu or another Debian-based Linux
- `git` and `curl`
- API keys for [Groq](https://console.groq.com), [Tavily](https://tavily.com) and [AviationStack](https://aviationstack.com)

## Installation

Run these commands from the project folder unless stated otherwise.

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

On Windows, activate the environment with `.venv\Scripts\activate` instead. The other setup commands in this guide are written for Ubuntu/Debian.

### 3. Set up PostgreSQL

Install PostgreSQL and check that it is running:

```bash
sudo apt install -y postgresql postgresql-client
sudo systemctl status postgresql
```

Create a database user and database:

```bash
sudo -u postgres createuser postgres_user --createdb --pwprompt
sudo -u postgres createdb langgraph_memory -O postgres_user
```

When prompted for a password, this guide uses `postgres`. Use it for local development only.

Test the connection, then type `\q` to exit:

```bash
psql -U postgres_user -d langgraph_memory -h localhost
```

### 4. Set up the AviationStack MCP server

```bash
git clone https://github.com/Pradumnasaraf/aviationstack-mcp.git
cd aviationstack-mcp
uv sync
cd ..
```

### 5. Configure environment variables

Create a `.env` file in the project folder:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
AVIATIONSTACK_API_KEY=your_aviationstack_api_key
AVIATION_STACK_API_KEY=your_aviationstack_api_key
DATABASE_URL=postgresql://postgres_user:postgres@localhost:5432/langgraph_memory
```

The MCP server reads `AVIATION_STACK_API_KEY`. Set both AviationStack variables to the same key.

Do not commit `.env` to version control.

## Usage

### Start the MCP server

In a separate terminal:

```bash
cd aviationstack-mcp
export AVIATION_STACK_API_KEY=your_aviationstack_api_key
uv run -m aviationstack_mcp mcp run
```

### Run in the terminal

```bash
source .venv/bin/activate
python main.py
```

### Run the web app

```bash
source .venv/bin/activate
streamlit run frontend.py
```

### Example prompt

> Plan a complete 7-day Japan trip including flights, hotels and sightseeing under $2500.

## Video Tutorial

[Watch the tutorial on YouTube](https://youtu.be/_5XF5CCnbDk)
