#!/usr/bin/env python3
import asyncio
import json
import urllib.request
import urllib.parse
import urllib.error
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

BASE_URL = "http://localhost:5000"

app = Server("todo-app")


def api_get(path: str) -> dict:
    with urllib.request.urlopen(f"{BASE_URL}{path}") as resp:
        return json.loads(resp.read())


def api_post(path: str, data: dict | None = None) -> dict | None:
    body = urllib.parse.urlencode(data or {}).encode()
    req = urllib.request.Request(f"{BASE_URL}{path}", data=body, method="POST")
    # Disable automatic redirect following
    opener = urllib.request.build_opener(urllib.request.HTTPHandler)
    try:
        resp = opener.open(req)
        content = resp.read()
        return json.loads(content) if content else None
    except urllib.error.HTTPError as e:
        # 302 redirect on POST is normal for form submission, treat as success
        if e.code in (301, 302, 303, 307, 308):
            return None
        raise RuntimeError(f"HTTP {e.code}: {e.reason}")


@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_todos",
            description="Get all todos from the todo list",
            inputSchema={"type": "object", "properties": {}},
        ),
        types.Tool(
            name="add_todo",
            description="Add a new todo item",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the todo"},
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "Priority level",
                        "default": "medium",
                    },
                },
                "required": ["title"],
            },
        ),
        types.Tool(
            name="delete_todo",
            description="Delete a todo item by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {"type": "integer", "description": "ID of the todo to delete"}
                },
                "required": ["id"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name == "get_todos":
        todos = api_get("/api/todos")
        return [types.TextContent(type="text", text=json.dumps(todos, indent=2))]

    elif name == "add_todo":
        title = arguments["title"]
        priority = arguments.get("priority", "medium")
        api_post("/add", {"title": title, "priority": priority})
        return [types.TextContent(type="text", text=f"Added todo: '{title}' (priority: {priority})")]

    elif name == "delete_todo":
        todo_id = arguments["id"]
        api_post(f"/delete/{todo_id}")
        return [types.TextContent(type="text", text=f"Deleted todo ID {todo_id}")]

    raise ValueError(f"Unknown tool: {name}")


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
