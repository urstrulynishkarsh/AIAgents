from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def generate_answer(query,results):
    context="\n\n".join(result["text"] for result in results)
    prompt=f"""ANswer the user's question using only the provided context.
    Context
    {context}
    Question
    {query}
    Rules:
    1. Use only the provided context.
    2. Do not invent information.
    3. If the answer is not present, say that the information is not available.
    4. Give a clear and concise answer."""

    response=client.chat.completions.create(
                    model=os.getenv("MODEL"),
                    messages=[
                        {
                            "role":"user",
                            "content":prompt
                        }
                    ],temperature=0
                )
    return response.choices[0].message.content.strip()