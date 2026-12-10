from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("files")
FILES = Path(__file__).parent.parent / "sandbox" / "files"

@mcp.tool()
def read_file(name: str) -> str:
    """Read a file by name, for example notes.txt."""
    path = FILES / Path(name).name
    if not path.exists():
        return f"Error: file {name} not found"
    return path.read_text(encoding="utf-8")

if __name__ == "__main__":
    mcp.run()