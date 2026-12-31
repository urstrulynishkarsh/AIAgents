import os
from dotenv import load_dotenv
# Load environment variables
load_dotenv()
from langchain_ollama import ChatOllama

model_name = os.getenv("MODEL_NAME", "qwen3:1.7b")
OLLAMA_BASE_URL=os.getenv("OLLAMA_BASE_URL","http://localhost:11434")
model=ChatOllama(model=model_name,base_url=OLLAMA_BASE_URL)
