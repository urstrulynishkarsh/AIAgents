from model import model

response=model.invoke("My name is Nishkarsh")

print("First response:")
print(response.content)

response=model.invoke("What is my name?")
print("Second response:")
print(response.content)
