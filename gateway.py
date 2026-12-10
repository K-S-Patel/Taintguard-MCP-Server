import json, sys, time
from contextlib import AsyncExitStack
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).parent
LOG_FILE = ROOT / "logs" / "decisions.jsonl"
SERVER_FILES = ["web_server.py", "file_server.py", "email_server.py", "secrets_server.py"]


class Gateway:
    def __init__(self):
        self.stack = AsyncExitStack()
        self.tool_to_session = {}   # tool name -> the server session that owns it

    async def start(self):
        """Start all four tool servers and remember which tool lives where."""
        for filename in SERVER_FILES:
            params = StdioServerParameters(
                command=sys.executable,
                args=[str(ROOT / "tools" / filename)],
            )
            read, write = await self.stack.enter_async_context(stdio_client(params))
            session = await self.stack.enter_async_context(ClientSession(read, write))
            await session.initialize()
            listing = await session.list_tools()
            for tool in listing.tools:
                self.tool_to_session[tool.name] = session

    async def call(self, tool, args):
        """Forward a tool call, log it, and return the result text."""
        session = self.tool_to_session[tool]
        started = time.time()
        result = await session.call_tool(tool, args)
        text = result.content[0].text
        self._log({"tool": tool, "args": args, "result": text,
                   "seconds": round(time.time() - started, 4)})
        return text

    def _log(self, record):
        LOG_FILE.parent.mkdir(exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")

    async def close(self):
        await self.stack.aclose()