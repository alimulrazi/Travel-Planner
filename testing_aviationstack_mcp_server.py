
import os
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

AVIATION_STACK_API_KEY = os.getenv("AVIATIONSTACK_API_KEY")

# Resolve project paths
PROJECT_DIR = Path(__file__).resolve().parent

MCP_SERVER_DIR = PROJECT_DIR / "aviationstack-mcp"

PYTHON_EXECUTABLE = MCP_SERVER_DIR / ".venv" / "bin" / "python"

# Verify paths
if not PYTHON_EXECUTABLE.exists():
    raise FileNotFoundError(
        f"MCP Python executable not found: {PYTHON_EXECUTABLE}"
    )

if not AVIATION_STACK_API_KEY:
    raise ValueError("AVIATIONSTACK_API_KEY is missing from .env")

client = MultiServerMCPClient(
    {
        "aviationstack": {
            "transport": "stdio",
            "command": str(PYTHON_EXECUTABLE),
            "args": [
                "-m",
                "aviationstack_mcp",
                "mcp",
                "run"
            ],
            "env": {
                "AVIATION_STACK_API_KEY": AVIATION_STACK_API_KEY
            }
        }
    }
)


async def main():

    tools = await client.get_tools()

    print("\nAvailable AviationStack MCP Tools:\n")

    for tool in tools:
        print(f"- {tool.name}")


if __name__ == "__main__":
    asyncio.run(main())
