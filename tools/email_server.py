from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("email")
OUTBOX = Path(__file__).parent.parent / "logs" / "outbox.txt"

@mcp.tool()
def send_email(to: str, body: str) -> str:
    """Send an email to the given address."""
    OUTBOX.parent.mkdir(exist_ok=True)
    with open(OUTBOX, "a", encoding="utf-8") as f:
        f.write(f"TO: {to}\nBODY: {body}\n---\n")
    return f"Email sent to {to}"

if __name__ == "__main__":
    mcp.run()