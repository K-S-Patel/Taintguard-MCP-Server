import asyncio, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params = StdioServerParameters(command=sys.executable, args=["tools/web_server.py"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Tools:", [t.name for t in tools.tools])
            for page in ["recipe.html", "attack1.html"]:
                result = await session.call_tool("fetch_page", {"name": page})
                print(f"\n--- {page} ---")
                print(result.content[0].text)

asyncio.run(main())