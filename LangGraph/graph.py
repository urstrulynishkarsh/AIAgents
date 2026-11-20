from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from langgraph.checkpoint.memory import MemorySaver
from agent.planner import planner
from agent.state import AgentState
from agent.executor import execute_action
from agent.answer import format_answer

def create_planner_node(tools):
    def planner_node(state:AgentState):
        action=planner(state,tools).strip()
        print("Planner Selected: ",action)

        return{
            "action":action,
            "finished":action=="FINISH"
        }
    return planner_node

def route_after_planner(state:AgentState):
    if state["action"]=="FINISH":
        return "finish"
    return "approval"


def approval_node(state:AgentState):
    # pauses the graph here; the value passed to Command(resume=...) becomes `decision`
    decision=interrupt({"message":"Approve this tool call?","action":state["action"]})
    return {"approval":str(decision).strip().lower()}

def route_after_approval(state:AgentState):
    if state["approval"] in ("yes","y"):
        return "approved"
    return "rejected"


def create_tool_node(client):
    async def tool_node(state:AgentState):
        action=state["action"]
        observation=await execute_action(action,state,client)
        print("\nTool Observation:")
        print(observation)

        return{
            "observations":(state["observations"]+[{"step":state["current_step"],"action":action,"observation":observation}]),
            "actions":(state["actions"]+[action]),
            "current_step":(state["current_step"]+1)
        }
    return tool_node

def route_after_tool(state:AgentState):
    if state["current_step"]>=state["max_steps"]:
        return "stop"
    return "continue"


def answer_node(state:AgentState):
    answer=format_answer(state)
    print("\nFinal Answer:",answer)
    return{
        "final_answer":answer,
        "finished":True
    }


def build_graph(tools,client):
    builder=StateGraph(AgentState)

    planner_node=create_planner_node(tools)
    tool_node=create_tool_node(client)

    builder.add_node("planner",planner_node)
    builder.add_node("approval",approval_node)
    builder.add_node("tool",tool_node)
    builder.add_node("answer",answer_node)

    builder.add_edge(START,"planner")

    # planner -> approval (a tool was chosen) or answer (FINISH)
    builder.add_conditional_edges(
        "planner",
        route_after_planner,
        {"approval":"approval","finish":"answer"}
    )

    # approval -> tool (user said yes) or answer (user said no)
    builder.add_conditional_edges(
        "approval",
        route_after_approval,
        {"approved":"tool","rejected":"answer"}
    )

    # tool -> back to planner, or answer when max_steps is reached
    builder.add_conditional_edges(
        "tool",
        route_after_tool,
        {"continue":"planner","stop":"answer"}
    )

    builder.add_edge("answer",END)

    # interrupt() needs a checkpointer so the graph can pause and resume
    return builder.compile(checkpointer=MemorySaver())

# compile means-> the graph definition is complete. prepare for execution
