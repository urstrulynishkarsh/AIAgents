
from openai import OpenAI
from dotenv import load_dotenv
import os

from retriever import load_documents
from text_embedding import create_embedding
from similarity import cosine_similarity

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

# Step 1: Load documents
documents = load_documents()

# Step 2: Create embeddings
document_embedding = {}

for filename, content in documents.items():
    document_embedding[filename] = create_embedding(content)

print("=" * 40)
print("       My RAG AI Assistant")
print("=" * 40)

while True:
    user_input = input("\nYou: ")

    if user_input.lower() == "quit":
        print("\nAI: Goodbye! Have a great day.")
        break

    if not document_embedding:
        print("\nAI: No documents available.")
        continue

    # Step 3: Embed user question
    question_embedding = create_embedding(user_input)

    # Step 4: Find most similar document
    bestscore = float("-inf")
    bestdocument = None

    for filename, embedding in document_embedding.items():

        score = cosine_similarity(
            question_embedding,
            embedding
        )

        if score > bestscore:
            bestscore = score
            bestdocument = filename

    # Step 5: Retrieve document context
    context = documents[bestdocument]

    # Step 6: Create RAG prompt
    prompt = f"""
Answer the question using only the following context.

If the answer is not available in the context,
say "I don't know based on the documents."

Context:
{context}

Question:
{user_input}
"""

    # Step 7: Ask LLM using retrieved context
    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    print("\nRetrieved Document:", bestdocument)
    print("Similarity Score:", bestscore)
    print("\nAI:", response.choices[0].message.content)
