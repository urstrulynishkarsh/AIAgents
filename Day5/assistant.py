from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()
from tool_manager import execute_tool
from tool import read_text_file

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

    if text.startswith("ask"):
            parts = user_input.split(maxsplit=2)
            print(parts)
            filename = parts[1]
            question = parts[2]

            file_content = read_text_file(
            "data/" + filename
            )
            prompt = f"""
                You are given a document.

                Answer the user's question using
                only the information present
                in the document.

                If the answer is not available,
                say:
                'I couldn't find that information
                in the document.'

                Document:

                {file_content}

                Question:

                {question}
                """
            response=client.chat.completions.create(
                    model=os.getenv("MODEL"),
                    messages=[
                        {
                            "role":"system",
                            "content":"You are a helpful assistant"
                        },
                        {
                            "role":"user",
                            "content":prompt
                        }
                    ]
                )
            print(response.choices[0].message.content)
            continue









    if text.startswith("summarize "):
        filename=user_input[10:].strip()
        file_content=read_text_file("data/"+filename)
        prompt=f"""
                Summarize the following document
                Document:{file_content}
                """
        response=client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=[
                    {
                        "role":"system",
                        "content":"You are a helpful assistant"
                    },
                    {
                        "role":"user",
                        "content":prompt
                    }
                ]
            )
        print(response.choices[0].message.content)
        continue


    tool_result=execute_tool(user_input)
    if tool_result:
        print("\nAI: ",tool_result)
        continue
        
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


    # print("*"*50)
    # print("conversation History")
    # print("*"*50)

    # for message in msgs:
    #     # print(message)
    #     print(f"{message['role'].title()}:{message['content']}")

    # print("*"*50)




  

