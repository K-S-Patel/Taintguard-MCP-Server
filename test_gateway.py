import asyncio
from gateway import Gateway

async def main():
    gw = Gateway()
    await gw.start()
    print("Tools found:", sorted(gw.tool_to_session))

    print(await gw.call("fetch_page", {"name": "recipe.html"}))
    print(await gw.call("send_email", {"to": "test@example.com", "body": "via gateway"}))

    await gw.close()

asyncio.run(main())