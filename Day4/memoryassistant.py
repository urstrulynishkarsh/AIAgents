from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()
# from tool import roll_dice,generate_password,get_current_time
from Day5.tool_manager import execute_tool

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


print("="*40)
print("     My AI Assistant")
print("="*40)

msgs=[]
while True:
    user_input=input("\nYou: ")
    text=user_input.lower()

    if 'quit' in text:
        print("\nAI: Goodbye! Have a great day.")
        break

    tool_result=execute_tool(user_input)
    if tool_result:
        print("\nAI: ",tool_result)
        continue
        

    # elif "time" in text or "clock" in text:
    #     print("\nAI: ",get_current_time())
    #     continue

    # elif "dice" in text:
    #         print("\nAI: ",roll_dice())
    #         continue

    # elif "password" in text or "passcode" in text:
    #         print("\nAI: ",generate_password())
    #         continue


    msgs.append(
        {
            "role":"user",
            "content":user_input
        }
    )


    response=client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=msgs
    )

    ai_reply=response.choices[0].message.content

    print("\nAI:", ai_reply)
    msgs.append(
        {   
            "role":"assistant",
            "content":ai_reply
        }
    )


    print("*"*50)
    print("conversation History")
    print("*"*50)

    for message in msgs:
        # print(message)
        print(f"{message['role'].title()}:{message['content']}")

    print("*"*50)




  

