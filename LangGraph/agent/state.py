from typing import TypedDict


class AgentState(TypedDict):
    user_request:str
    current_step:int
    max_steps:int
    actions:list
    observations:list
    action:str
    approval:str
    finished:bool

    final_answer:str

    



# def add_action(state,action):
#     state["actions"].append(action)

# def record_observation(state, action,observation):
#     state["observations"].append(
#         {
#             "step":state["current_step"],
#             "action":action,
#             "observation":observation
#         }
#     )

# def next_step(state):
#     state["current_step"]+=1


# def can_continue(state):
#     return(
#         not state["finished"] and state["current_step"]<state["max_steps"]
#     )


# def finish(state,answer):
#     state["final_answer"]=answer
#     state["finished"]=True



