from agent import *
from crewai import Task

research_task=Task(
    description=(
        "Research autonomous AI agents. "
        "Explain the agent loop, tools, "
        "state and observations. "
        "Before completeing the task, use "
        "the MCP Current Time tool and "
        "include the returned time. "
    ),
    expected_ouput=(
        "A concise technical explanation "
        "including the current time "
        "obtained from the MCP tool."
    ),
    agent=Researcher
)

coding_task=Task(
    description=(
            "Using the research provided by "
            "the researcher, create a simple "
            "Python example of an AI agent loop. "
        ),
    expected_ouput=(
            "A complete Python code example "
            "write a short explanation."
    ),
    agent=Coder,
    context=[research_task]
)

review_task=Task(
    description=(
            "Review the python code produced "
            "by the developer. Identify "
            "errors and suggest improvements. "
        ),
    expected_ouput=(
            "A code review containing "
            "identified problems and "
            "recommended improvements."
    ),
    agent=Reviewer,
    context=[coding_task]
)