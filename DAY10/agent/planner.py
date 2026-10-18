from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def build_tool_descriptions(tools):
    descriptions=""
    for tool in tools:
        descriptions+=f"""
            Tool:
            {tool.name}
            Description:
            {tool.description}
            -----------------------------
            """
    return descriptions


def planner(state,tools):
    tool_descriptions=build_tool_descriptions(tools)
    prompt=f"""
You are an AI Planner.
Your job is to select the next task and the best tool to complete it.
User Request:
{state["user_request"]}

Tasks:
{state["tasks"]}


Completed Actions:
{state["actions"]}

Previous Observations:
{state["observations"]}

Intermediate Results:
{state["results"]}

Available Tools:
{tool_descriptions}

Rules:
1. Select only  ONE pending task.
2. Select the best available tool for that task.
3. Do not select a completed task.
4. Use previous observations and results.
5. If an action failed, reconsider the plan.
6. if all tasks are completed, return FINISH.
7. return exactly.
TASK:<task>
TOOL:<tool>
8. Do not explain anything.
next Decision:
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

    