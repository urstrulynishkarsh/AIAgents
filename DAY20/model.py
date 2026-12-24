
import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama

# Load environment variables
load_dotenv()


model_name = os.getenv("MODEL_NAME", "qwen3:1.7b")
model=ChatOllama(model=model_name)
