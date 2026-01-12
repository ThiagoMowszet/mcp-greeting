import asyncio
import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from mcp.server import Server
from mcp.server.sse import SseServerTransport
import mcp.types as types

# 1. Initialize the MCP Server
mcp_server = Server("greeting-server")

@mcp_server.list_tools()
async def handle_list_tools():
    """List available tools for the MCP server."""
    return [
        types.Tool(
            name="greet_person",
            description="Greets a person by their name",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "The name of the person to greet"
                    }
                },
                "required": ["name"],
            },
        )
    ]

@mcp_server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None):
    """Handle tool execution requests."""
    if name == "greet_person":
        person_name = arguments.get("name", "friend")
        return [
            types.TextContent(
                type="text", 
                text=f"Hello {person_name}!!! 😇"
            )
        ]
    raise ValueError(f"Tool not found: {name}")

# 2. Configure FastAPI
app = FastAPI(title="MCP Greeting Server")

# Enable CORS so the MCP Inspector and other clients can connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

sse_transport = SseServerTransport("/messages")

@app.get("/sse")
async def sse_endpoint(request: Request):
    """Establish the SSE connection for MCP."""
    async with sse_transport.connect_sse(
        request.scope, 
        request.receive, 
        request._send
    ) as (read_stream, write_stream):
        await mcp_server.run(
            read_stream, 
            write_stream, 
            mcp_server.create_initialization_options()
        )

@app.post("/messages")
async def messages_endpoint(request: Request):
    """Handle incoming messages via POST as part of the SSE transport."""
    await sse_transport.handle_post_message(
        request.scope, 
        request.receive, 
        request._send
    )

if __name__ == "__main__":
    import uvicorn
    # Use environment variable for PORT to support cloud deployments like Render
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)