
import os
import asyncio
from pathlib import Path
from dotenv import load_dotenv

from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv(override=True)

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

# Resolve project paths
PROJECT_DIR = Path(__file__).resolve().parent

# Weather MCP server script
WEATHER_SERVER_SCRIPT = PROJECT_DIR / "testing_weather_mcp_server.py"

# Main project virtual environment
PYTHON_EXECUTABLE = PROJECT_DIR / ".venv" / "bin" / "python"

# Verify paths
if not PYTHON_EXECUTABLE.exists():
    raise FileNotFoundError(
        f"Python executable not found: {PYTHON_EXECUTABLE}"
    )

if not WEATHER_SERVER_SCRIPT.exists():
    raise FileNotFoundError(
        f"Weather MCP server not found: {WEATHER_SERVER_SCRIPT}"
    )

if not OPENWEATHER_API_KEY:
    raise ValueError("OPENWEATHER_API_KEY is missing from .env")

client = MultiServerMCPClient(
    {
        "weather": {
            "transport": "stdio",
            "command": str(PYTHON_EXECUTABLE),
            "args": [
                str(WEATHER_SERVER_SCRIPT)
            ],
            "env": {
                **os.environ,
                "OPENWEATHER_API_KEY": OPENWEATHER_API_KEY
            }
        }
    }
)


async def main():

    print("Loading Weather MCP tools...")

    tools = await client.get_tools()

    print("Tools loaded successfully!\n")

    for tool in tools:
        print(f"- {tool.name}")


if __name__ == "__main__":
    asyncio.run(main())
