from crewai import Agent
from llm import llm
from mcp_tools import *

Researcher=Agent(
    role="AI Researcher",
    goal=(
        "Research AI agent concepts"
        "and provide accurate information."
    ),
    backstory=(
        "You are an AI researcher "
        "specialized in AI agents."
    ),
    llm=llm,
    tools=[mcp_current_time],
    verbose=True
)

Coder=Agent(
    role="Python Developer",
    goal=(
        "create clear and correct"
        "python code based on research."
    ),
    backstory=(
        "You are an experienced Python "
        "developer who writes clean and "
        "practical code."
    ),
    llm=llm,
    verbose=True
)

Reviewer=Agent(
    role="Code Reviwer",
    goal=(
        "Reviwe generated code"
        "and identify problems."
    ),
    backstory=(
        "You are a senior Python reviewer "
        "focused on correctness and quality. "
    ),
    llm=llm,
    verbose=True
)
