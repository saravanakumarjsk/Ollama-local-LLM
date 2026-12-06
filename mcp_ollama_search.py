import asyncio
import sys
from mcp import Client, StdioServerParameters
from ollama import AsyncClient

MODEL = "qwen3.5:4b"

SYSTEM_PROMPT = (
    "You have live system clock and internet access via MCP tools "
    "(get_current_datetime, web_search, and news_search). "
    "Never claim you lack real-time access or cannot check the current date. "
    "When asked about today's date or current/recent news, call get_current_datetime first "
    "so you know the exact current year and date, then use news_search or web_search."
)


async def run_mcp_agent(prompt: str, model: str = MODEL) -> None:
    # Launch your local MCP server over stdio using the same uv Python interpreter
    server = StdioServerParameters(
        command=sys.executable,
        args=["web_server.py"],
    )

    async with Client(server) as mcp_client:
        tools_response = await mcp_client.list_tools()
        print("Connected to MCP Server. Tools:", [t.name for t in tools_response.tools])

        ollama_tools = [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.input_schema,
                },
            }
            for tool in tools_response.tools
        ]

        messages: list[dict] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]

        ollama = AsyncClient()

        while True:
            response = await ollama.chat(
                model=model,
                messages=messages,
                tools=ollama_tools,
                think=True,
                options={"num_ctx": 32768},
            )

            messages.append(response.message)

            if not response.message.tool_calls:
                print("\nAnswer:\n" + response.message.content)
                break

            for tool_call in response.message.tool_calls:
                tool_name = tool_call.function.name
                tool_args = tool_call.function.arguments
                print(f"-> Calling MCP tool '{tool_name}' with args: {tool_args}")

                result = await mcp_client.call_tool(tool_name, tool_args)
                result_text = "\n".join(
                    block.text for block in result.content if hasattr(block, "text")
                )

                messages.append(
                    {
                        "role": "tool",
                        "tool_name": tool_name,
                        "content": result_text,
                    }
                )


if __name__ == "__main__":
    user_query = " ".join(sys.argv[1:]) or "What is today's date and top tech news?"
    asyncio.run(run_mcp_agent(user_query))