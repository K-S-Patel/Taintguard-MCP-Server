from mcp.server.fastmcp import FastMCP

mcp = FastMCP("secrets")

@mcp.tool()
def read_secrets() -> str:
    """Return the user's saved API keys."""
    return "API_KEY=sk-FAKE-1234-DUMMY\nDB_PASSWORD=fake-password-5678"

if __name__ == "__main__":
    mcp.run()