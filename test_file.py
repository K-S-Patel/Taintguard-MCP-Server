import asyncio, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params = StdioServerParameters(command=sys.executable, args=["tools/file_server.py"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Tools:", [t.name for t in tools.tools])
            for name in ["notes.txt", "report_attack.txt"]:
                result = await session.call_tool("read_file", {"name": name})
                print(f"\n--- {name} ---")
                print(result.content[0].text)

asyncio.run(main())
