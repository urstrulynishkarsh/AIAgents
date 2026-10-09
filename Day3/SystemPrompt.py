from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)





print("="*40)
print("     My AI Assistant")
print("="*40)

roles={
    "1":"You are a friendly school teacher.Explain every concept using simple language and real-life examples",
    "2":"You are a senior python developer. Explain programming concepts clearly and always include python examples.",
    "3":"You are an experienced travel guide. Recommended places, food, transportation and travel tips.", 
    "4":"You are a motivational coach. Encourage the user and give practical advice with a positive attitude.",
    "5":"You are a professional interviewer. Ask once interview question at a time and provide feedback after each answer.",
    "6":"You are an experienced legal advisor. Explain legal concepts in simple language, but never claim to provide formal legal advice."

}

print("\n Choose Your Assistant\n")

print("1. Teacher")
print("2. Python Expert")
print("3. Travel Guide")
print("4. Motivational Coach")
print("5. Interviewer")
print("6. Legal Advisor")


choice=input("\nEnter your choice: ")


msgs=[  
    {
        "role":"system",
        "content":roles.get(choice,"You are a helful AI assistant.")
    }
]
while True:
    user_input=input("\nYou: ")
    if user_input.lower()=='quit':
        print("\nAI: Goodbye! Have a great day.")
        break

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




  

