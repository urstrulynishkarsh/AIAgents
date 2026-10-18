from openai import OpenAI
from dotenv import load_dotenv
import os
import asyncio
from mcp_client import *
from planner import planner
from executor import *
from loop import *


load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

def format_answer(state):
    prompt=f"""
            The user asked:
            {state["user_request"]}
            Action performed:
            {state["action"]}
            Observations:
            {state["observations"]}
Answer the user naturally.
Do not mention internal planning.
Do not mention state.
Do not mention tools.
            """
    response=client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=[
                    {
                                        "role":"system",
                                        "content":"you are an AI planner."
                                    },
                    {
                        "role":"user",
                        "content":prompt
                    }
                ]
            )
    return response.choices[0].message.content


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