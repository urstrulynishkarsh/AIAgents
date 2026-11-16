from fastmcp import Client

async def connect(server):
    """
    Connect to the MCP Server.
    """

    client=Client(server)
    await client.__aenter__()
    print(f"connected to:{server}")
    return client

async def disconnect(client):
    """
    Close the MCP Connection.
    """
    await client.__aexit__(
        None,None,None
    )
    # async def disconnect(client):

async def discover_tools(client):
    """Retrieve all tool from the server."""
    tools=await client.list_tools()
    return tools


async def excecute_tool(client,tool_name,arguments=None):
    """Execute a tool."""
    if arguments is None:
        arguments={}
    result=await client.call_tool(tool_name,arguments)
    return result

