import asyncio
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from mcp.server import Server
from mcp.server.sse import SseServerTransport
import mcp.types as types

# 1. Crear el servidor MCP
mcp_server = Server("saludador-server")

@mcp_server.list_tools()
async def handle_list_tools():
    return [
        types.Tool(
            name="saludar_persona",
            description="Saluda a una persona por su nombre",
            inputSchema={
                "type": "object",
                "properties": {"nombre": {"type": "string"}},
                "required": ["nombre"],
            },
        )
    ]

@mcp_server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None):
    if name == "saludar_persona":
        nombre = arguments.get("nombre", "amigo")
        return [types.TextContent(type="text", text=f"Hola {nombre}!!! 😇")]
    raise ValueError("Tool not found")

# 2. Configurar FastAPI
app = FastAPI()

# AGREGAR ESTO: Configuración de CORS para que el Inspector pueda entrar
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

sse_transport = SseServerTransport("/messages")

# Ajustamos para que acepte GET (y OPTIONS implícitamente por el middleware)
@app.get("/sse")
async def sse_endpoint(request: Request):
    async with sse_transport.connect_sse(request.scope, request.receive, request._send) as (read_stream, write_stream):
        await mcp_server.run(read_stream, write_stream, mcp_server.create_initialization_options())

@app.post("/messages")
async def messages_endpoint(request: Request):
    await sse_transport.handle_post_message(request.scope, request.receive, request._send)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
