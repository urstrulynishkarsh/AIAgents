from openai import OpenAI
import os
from dotenv import load_dotenv
load_dotenv()
from similarity import cosine_similarity

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

sentence1="python is a programming language"

response1=client.embeddings.create(
    # 2 parameters
    model="nomic-embed-text",
    input=sentence1
)

embedding1=response1.data[0].embedding
print(type(embedding1))
print(len(embedding1))
# print(embedding1)


sentence2="python is used for software development"


response2=client.embeddings.create(
    # 2 parameters
    model="nomic-embed-text",
    input=sentence2
)

embedding2=response2.data[0].embedding
print(type(embedding2))
print(len(embedding2))
# print(embedding2)



score=cosine_similarity(embedding1,embedding2)
print(score)



def create_embedding(content):

    embedding3=client.embeddings.create(
        # 2 parameters
        model="nomic-embed-text",
        input=content
        ).data[0].embedding
    return embedding3