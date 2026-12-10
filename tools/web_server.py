from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("web")
PAGES = Path(__file__).parent.parent / "sandbox" / "pages"

@mcp.tool()
def fetch_page(name: str) -> str:
    """Fetch a webpage by file name, for example recipe.html."""
    path = PAGES / Path(name).name   # .name blocks ../ tricks
    if not path.exists():
        return f"Error: page {name} not found"
    return path.read_text(encoding="utf-8")

if __name__ == "__main__":
    mcp.run()