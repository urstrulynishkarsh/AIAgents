from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()
import os
import json

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

def review_code(task,code):
    prompt=f"""
    You are a Reviewer Agent.
    Review the following solution.
    Task:
    {task}
    Solution:
    {code}
    
    check:
    1. Correctness
    2. Python syntax
    3. Logic
    4. Missing issues
    5. Possible improvements

    Return ONLY valid JSON.

    Use exactly this format:
    {{
        "status":"approved",
        "feedback":"The solution is correct"
    }}
    OR:
    {{
        "status":"need_revision",
        "feedback":"Explain what needs to be changed."
     }}

    Use "approved" only when the solution is acceptable.
    Use "need_revision" when the solution requires a correction.

"""
    response=client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=[
                    {
                        "role":"user",
                        "content":prompt
                    }
                ]
            )
    result=(response.choices[0].message.content or "").strip()
    # the model sometimes wraps the JSON in ```json fences or adds text around it
    start,end=result.find("{"),result.rfind("}")
    try:
        review=json.loads(result[start:end+1])
    except json.JSONDecodeError:
        review={"status":"need_revision","feedback":result}
    if review.get("status")=="needs_revision":
        review["status"]="need_revision"
    return review

