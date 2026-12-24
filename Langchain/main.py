# first part
from model import model

# reponse=model.invoke(
#     "Explain what an AI agent is in two sentences."
# )

# print(response.content)

# second part
from prompt import prompt

# messages=prompt.invoke(
#     {
#         'question':"what is an autonomous AI agent?"
#     }
# )

# response=model.invoke(messages)
# print(response.content)

# third part 
# chain=prompt|model

# response=chain.invoke(
#     {
#         "question":"What is an autonomous Agent?"
#     }
# )
# print(response.content)



from langchain_core.output_parsers import StrOutputParser
# parser=StrOutputParser()
# chain=(prompt|model|parser)

# response=chain.invoke(
#     {
#         "question":"What is an autonomous Agent?"
#     }
# )
# print(response)

# fourth
from tools import *
tools=[current_time,roll_dice,generate_password]
model_with_tools=model.bind_tools(tools)
response1=model_with_tools.invoke(
    "WHat is current time?"
)
# print("First response:", response1)
# Step 2: Execute the tool
for tool_call in response1.tool_calls:

    tool_name = tool_call["name"]
    tool_args = tool_call["args"]

    available_tools = {
        "current_time": current_time,
        "roll_dice": roll_dice,
        "generate_password": generate_password
    }

    selected_tool = available_tools[tool_name]

    result = selected_tool.invoke(tool_args)

    print("Tool Name:", tool_name)
    print("Current Time:", result)



parser=StrOutputParser()
chain=(prompt|model|parser)

response=chain.invoke({
    'question':"what is an autonomous AI agent?"
})



# print(response)


from langchain.agents import create_agent
# agent=create_agent(model=model,tools=tools)

# result=agent.invoke(
#     {
#         "messages":[
#             {
#                 "role":"user",
#                 "content":"what is the current time?"
#             }
#         ]
#     }
# )
# print(result['messages'][-1].content)

import asyncio
from mcp_tools import client

async def main():
    tools = await client.get_tools()

    agent = create_agent(model=model, tools=tools)

    result = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "what is the current time?"
                }
            ]
        }
    )

    print("\nFinal Answer:")
    print(result["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())















