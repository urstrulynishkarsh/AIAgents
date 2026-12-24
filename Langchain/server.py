from datetime import datetime
from fastmcp import FastMCP
import random
import secrets
import string

from zoneinfo import ZoneInfo
mcp=FastMCP("Time Server")

@mcp.tool()
# this decorator tells the server : this function is available to mcp client

def current_time():
    #Tool descriptor
    """Return the current date and time in Indian Standard Time."""
    return datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).strftime("%d-%m-%Y %I:%M:%S %p")

@mcp.tool()
def roll_dice():
    """Roll a six-sided dice."""
    return random.randint(1,6)

@mcp.tool()
def generate_password(length:int=12):
    """Generate a secure password."""
    characters=(
        string.ascii_letters+string.digits+string.punctuation
    )
    return "".join(secrets.choice(characters) for _ in range(length))


if __name__=="__main__":
    print("Starting MCP Server....")
    mcp.run()

