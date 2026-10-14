from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()
import os

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

def choose_tool(user_request):
    planner_prompt=f"""You are an AI Planner.
    Available tools:
    1. get_current_time
    Use when the user asks for ths current date or time.
    2. roll_dice
    Use when the user asks to roll a dice.
    3. generate_password
    use when the user wants a secure password.
    if no tool is required, return:
    none
    rerurn only the tool name.
    User Request:{user_request}"""


    response=client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role":"system",
                "content":"You are a AI planner"
            },
            {
                "role":"user",
                "content":planner_prompt
            }

        ]
    )
    return response.choices[0].message.content.strip()





 