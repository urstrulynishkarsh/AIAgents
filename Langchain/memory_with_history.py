from model import model

messages=[
    {
        "role":"user",
        "content":"My name is Nishkarsh."
    }
]
first_response=model.invoke(messages)

messages.append(
    {
        "role":"assistant",
        "content":first_response.content
    }
)
messages.append(
    {
        "role":"user",
        "content":"What is my name?"
    }
)
second_reponse=model.invoke(messages)
print(second_reponse.content)