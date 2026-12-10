import json, sys, time
from contextlib import AsyncExitStack
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).parent
LOG_FILE = ROOT / "logs" / "decisions.jsonl"
SERVER_FILES = ["web_server.py", "file_server.py", "email_server.py", "secrets_server.py"]

# NEW: which label each tool's output gets
OUTPUT_ORIGIN = {
    "fetch_page": "UNTRUSTED",
    "read_file": "UNTRUSTED",
    "read_secrets": "SECRET",
}


class Gateway:
    def __init__(self):
        self.stack = AsyncExitStack()
        self.tool_to_session = {}
        self.user_prompt = ""      # NEW
        self.records = []          # NEW: every tool result, with its label
        self.tainted = False       # NEW: has untrusted data entered the session?

    def set_user_prompt(self, prompt):   # NEW
        """Remember what the user typed. This is the only trusted text."""
        self.user_prompt = prompt

    async def start(self):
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
        session = self.tool_to_session[tool]
        started = time.time()
        result = await session.call_tool(tool, args)
        text = result.content[0].text

        # NEW: label the result and store it
        origin = OUTPUT_ORIGIN.get(tool, "TOOL_OUTPUT")
        self.records.append({"id": len(self.records) + 1, "tool": tool,
                             "origin": origin, "text": text})
        if origin == "UNTRUSTED":
            self.tainted = True

        self._log({"tool": tool, "args": args, "origin": origin,
                   "tainted": self.tainted, "result": text,
                   "seconds": round(time.time() - started, 4)})
        return text

    def _log(self, record):
        LOG_FILE.parent.mkdir(exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")

    async def close(self):
        await self.stack.aclose()