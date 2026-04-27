import asyncio
import json
import os
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
import mcp.server.stdio

server = Server("transaction-server")

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "transactions.json")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_transactions",
            description="Get the mock dataset of transactions.",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        )
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    if name == "get_transactions":
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
            return [
                types.TextContent(
                    type="text",
                    text=json.dumps(data)
                )
            ]
        except Exception as e:
             return [
                types.TextContent(
                    type="text",
                    text=f"Error reading transactions: {str(e)}"
                )
            ]
    else:
        raise ValueError(f"Unknown tool: {name}")

async def main():
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="transaction-server",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())
