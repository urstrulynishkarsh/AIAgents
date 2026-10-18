from mcp_client import excecute_tool


async def execute_action(action,state,client):
    result=await excecute_tool(client,action)
    if(hasattr(result,"content")):
        if result.content:
            return result.content[0].text
        return str(result)
