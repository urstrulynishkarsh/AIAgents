"""
MCP authentication example: bearer-token auth over HTTP.

Run the server (terminal 1):   python auth_example.py server
Run the client (terminal 2):   python auth_example.py client

The client connects three times:
  1. with a valid "admin" token   -> can call every tool
  2. with a valid "reader" token  -> can call tools, but admin_only is refused
  3. with a wrong token           -> rejected with 401 Unauthorized
"""

import asyncio
import sys

from fastmcp import Client, FastMCP
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier
from fastmcp.server.dependencies import get_access_token

URL = "http://127.0.0.1:8766/mcp"

# ---------------------------------------------------------------- server ---

# Demo tokens. StaticTokenVerifier stores them in plain text, so it is only
# for learning/testing. In production use JWTVerifier or an OAuth provider.
TOKENS = {
    "admin-secret-123": {"client_id": "alice", "scopes": ["read", "admin"]},
    "reader-secret-456": {"client_id": "bob", "scopes": ["read"]},
}

auth = StaticTokenVerifier(tokens=TOKENS, required_scopes=["read"])
mcp = FastMCP("Secure Weather Server", auth=auth)


@mcp.tool()
def whoami() -> dict:
    """Return the identity attached to the caller's token."""
    token = get_access_token()
    return {"client_id": token.client_id, "scopes": token.scopes}


@mcp.tool()
def get_weather(city: str) -> str:
    """Return weather information of a city (any authenticated user)."""
    data = {"Delhi": "Sunny, 32°C", "Paris": "Cloudy, 9°C"}
    return data.get(city, "Weather data not available")


@mcp.tool()
def admin_only() -> str:
    """Only tokens with the 'admin' scope may call this."""
    token = get_access_token()
    if "admin" not in token.scopes:
        raise PermissionError(f"{token.client_id} lacks the 'admin' scope")
    return f"Welcome, admin {token.client_id}!"


# ---------------------------------------------------------------- client ---

async def try_token(label: str, token: str):
    print(f"\n=== {label} ===")
    try:
        async with Client(URL, auth=token) as client:
            me = await client.call_tool("whoami", {})
            print("whoami      ->", me.data)

            weather = await client.call_tool("get_weather", {"city": "Paris"})
            print("get_weather ->", weather.data)

            result = await client.call_tool("admin_only", {}, raise_on_error=False)
            if result.is_error:
                print("admin_only  -> DENIED:", result.content[0].text)
            else:
                print("admin_only  ->", result.data)
    except Exception as e:
        print("Connection refused ->", type(e).__name__, e)


async def run_client():
    await try_token("Admin token", "admin-secret-123")
    await try_token("Reader token", "reader-secret-456")
    await try_token("Wrong token", "not-a-real-token")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "server":
        print("Starting Secure Weather Server on", URL, file=sys.stderr)
        mcp.run(transport="http", host="127.0.0.1", port=8766)
    elif mode == "client":
        asyncio.run(run_client())
    else:
        print("Usage: python auth_example.py [server|client]")
