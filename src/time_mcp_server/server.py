import random
import secrets
import string
from datetime import datetime

from fastmcp import FastMCP


mcp = FastMCP(name="Time Server")


@mcp.tool()
def current_time():
    """return the current date and time"""
    return datetime.now().strftime("%d-%m-%Y %l:%M:%S %p")


@mcp.tool()
def generate_password(length: int = 12) -> str:
    """return the auto generate random password"""
    character = (string.ascii_letters + string.digits + string.punctuation)
    password = "".join(secrets.choice(character) for _ in range(length))
    return password


@mcp.tool()
def roll_dice() -> int:
    """return random roll dice"""
    return random.randint(1, 6)


if __name__ == "__main__":
    print("MCP server starting....")
    mcp.run()
