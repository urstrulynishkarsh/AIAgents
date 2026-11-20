import asyncio
from mcp_client import *
from graph import build_graph
from langgraph.types import Command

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
        # print(tool.description)

    graph=build_graph(tools,client)

    user_request=input("\nUser:")

    initial_state={
            "user_request":user_request,
            "current_step":0,
            "max_steps":5,
            "actions":[],
            "observations":[],
            "action":"",
            "approval":"",
            "finished":False,
            "final_answer":""
    }

    config={"configurable":{"thread_id":"demo-1"}}

    # the checkpointer needs a thread_id to save and resume the paused graph
    # config={"configurable":{"thread_id":"1"}}

    result=await graph.ainvoke(initial_state,config)

    # while the graph is paused at the approval node, ask the user and resume
    snapshot=await graph.aget_state(config)
    while snapshot.next:
        decision=input(f"\nApprove tool call '{snapshot.values['action']}'? (yes/no): ")
        result=await graph.ainvoke(Command(resume=decision),config)
        snapshot=await graph.aget_state(config)

    print("\nfinal answer")
    print("---------------------")
    print(result["final_answer"])


    await disconnect(client)


if __name__=="__main__":
    asyncio.run(main())