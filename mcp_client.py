import os
import asyncio

from dotenv import load_dotenv
from pathlib import Path
from langchain_mcp_adapters.client import MultiServerMCPClient

#load_dotenv()
load_dotenv(override=True)

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

AVIATION_STACK_API_KEY = os.getenv("AVIATIONSTACK_API_KEY")

# Resolve project paths
PROJECT_DIR = Path(__file__).resolve().parent

MCP_SERVER_DIR = PROJECT_DIR / "aviationstack-mcp"

PYTHON_EXECUTABLE = MCP_SERVER_DIR / ".venv" / "bin" / "python"

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

# Weather MCP server script
WEATHER_SERVER_SCRIPT = PROJECT_DIR / "testing_weather_mcp_server.py"

client = MultiServerMCPClient(
    {
        "tavily": {
            "transport": "streamable_http",
            "url": f"https://mcp.tavily.com/mcp/?tavilyApiKey={TAVILY_API_KEY}"
        },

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
        },
        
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


# tools discovery
# async def main():

#     tools = await client.get_tools()

#     print("\nAvailable MCP Tools:\n")

#     for tool in tools:
#         print(tool.name)


async def main():
    tools = await client.get_tools()

    search_tool = next(
        tool
        for tool in tools
        if tool.name == "tavily_search"
    )

    result = await search_tool.ainvoke(
        {
            "query": "Best hotels in Delhi"
        }
    )

    print(result)

# asyncio.run(main()) 


# search_tool = None

# async def initialize_mcp():
#     global search_tool
#     if search_tool is not None:
#         return

#     tools = await client.get_tools()
#     print("\nAvailable MCP Tools:")

#     for tool in tools:
#         print(tool.name)

#     search_tool = next(
#         tool
#         for tool in tools
#         if tool.name == "tavily_search"
#     )



search_tool = None
aviation_tools = {}

async def initialize_mcp():
    """
    Initializes MCP tools if not already initialized.
    This function is idempotent and safe to call multiple times; 
    it will only perform initialization on the first call.
    """

    global search_tool
    global aviation_tools

    if search_tool is not None and aviation_tools:
        return

    tools = await client.get_tools()

    print("\nAvailable MCP Tools:\n")

    for tool in tools:
        print(tool.name)

    search_tool = next(
        tool
        for tool in tools
        if tool.name == "tavily_search"
    )

    aviation_tools = {
        tool.name: tool
        for tool in tools
        if tool.name != "tavily_search"
    }

async def tavily_mcp_search(query: str):
    await initialize_mcp()
    result = await search_tool.ainvoke(
        {
            "query": query
        }
    )
    return result

async def aviation_mcp_call(
    tool_name: str,
    tool_args: dict = None
):
    """
    Calls the specified aviation tool with the provided arguments.

    Args:
        tool_name (str): The name of the aviation tool to invoke.
        tool_args (dict, optional): Arguments to pass to the tool. Should be a dictionary. Defaults to None.

    Returns:
        The result of the tool invocation, or an error message if the tool is not found.
    """

    await initialize_mcp()

    tool = aviation_tools.get(tool_name)

    if tool is None:
        return f"Tool '{tool_name}' not found."

    result = await tool.ainvoke(tool_args or {})

    return result


async def get_airports():

    await initialize_mcp()

    tool = aviation_tools.get("list_airports")

    if not tool:
        return "Airport tool unavailable"

    result = await tool.ainvoke({})

    return result


async def get_airlines():

    await initialize_mcp()

    tool = aviation_tools.get("list_airlines")

    if not tool:
        return "Airline tool unavailable"

    result = await tool.ainvoke({})

    return result


weather_tool = None
forecast_tool = None

async def initialize_weather_tools():

    global weather_tool, forecast_tool

    if weather_tool is not None:
        return

    tools = await client.get_tools()

    weather_tool = next(
        t for t in tools
        if t.name == "get_current_weather"
    )

    forecast_tool = next(
        t for t in tools
        if t.name == "get_forecast"
    )


async def weather_mcp_search(city: str):

    await initialize_weather_tools()

    return await weather_tool.ainvoke(
        {
            "city": city
        }
    )


async def forecast_mcp_search(city: str):

    await initialize_weather_tools()

    return await forecast_tool.ainvoke(
        {
            "city": city
        }
    )




from langchain_groq import ChatGroq

# LLM
llm = ChatGroq(
    model="llama-3.3-70b-versatile"
)

###################################
# Destination Extractor
###################################

def extract_destination(query: str):

    prompt = f"""
    Extract only the destination city or country.

    Query:
    {query}

    Return only destination name.
    """

    response = llm.invoke(prompt)

    return response.content.strip()


if __name__ == "__main__":
    asyncio.run(main())