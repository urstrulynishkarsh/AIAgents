import asyncio
from mcp_client import *
from planner import planner
from executor import *
from loop import *
from answer import *


async def main():
    #first step
    client=await connect()

    # second step
    tools=await discover_tools(client)

    print()
    print("Available Tools")
    print()

    for tool in tools:
        print(tool.name)
        print(tool.description)

    user_request=input("User:")
    state=await run_agent_loop(
        user_request,planner,execute_action,format_answer,tools,client
    )

    print()
    print("final answer")
    print(state["final_answer"])


    await disconnect(client)


if __name__=="__main__":
    asyncio.run(main())