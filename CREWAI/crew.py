from crewai import Crew,Process
from agent import *
from tasks import *
from llm import manager_llm

crew=Crew(
    agents=[Researcher,Coder,Reviewer],
    tasks=[research_task,coding_task,review_task],
    process=Process.hierarchical,
    manager_llm=manager_llm,
    memory=True,
    verbose=True
)