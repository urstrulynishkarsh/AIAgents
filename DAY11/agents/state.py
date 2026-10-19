

def create_state(user_request,max_steps=5):
    return {
        "user_request":user_request,
        "current_step":0,
        "tasks":[],
        "current_task":None,
        "max_steps":max_steps,
        "actions":[],
        "results": [],
        "memories":[],
        "observations":[],
        "finished":False,
        "final_answer":""
    }


def add_task(state,task):
    state["tasks"].append({
        "task":task,
        "status":"pending"
    })

def complete_task(state,task):
    for item in state["tasks"]:
        if item["task"]==task:
            item['status']="completed"
            return


def add_action(state,action):
    state["actions"].append(action)

def add_memory(state,memory):
    state["memories"].append(memory)

def record_observation(state, action,observation):
    state["observations"].append(
        {
            "step":state["current_step"],
            "action":action,
            "observation":observation
        }
    )

def get_pending_tasks(state):
    return [ item["task"] for item in state["tasks"] if item["status"]=="pending"]   


def all_tasks_completed(state):
    return all(item["status"]=='completed' for item in state["tasks"])


def add_result(state,result):
    state["results"].append(result)


def next_step(state):
    state["current_step"]+=1


def can_continue(state):
    return(
        not state["finished"] and state["current_step"]<state["max_steps"]
    )


def finish(state,answer):
    state["final_answer"]=answer
    state["finished"]=True
