import json
#python can directly work with sqlite
import sqlite3
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()

DATABASE="memory.db"

embedding_client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

# ---------------------------------------------------------------------------
# Database setup
# ---------------------------------------------------------------------------
def create_database():
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS memories(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_message TEXT,
        assistant_message TEXT,
        embedding TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )  ''')
    connection.commit()
    connection.close()

# ---------------------------------------------------------------------------
# Embeddings
# ---------------------------------------------------------------------------
def create_embedding(text):
    response1 = embedding_client.embeddings.create(
        # 2 parameters
        model="nomic-embed-text",
        input=text
    )
    return response1.data[0].embedding


def cosine_similarity(vector1,vector2):
    v1=np.array(vector1,dtype=np.float32)
    v2=np.array(vector2,dtype=np.float32)
    denom=np.linalg.norm(v1)*np.linalg.norm(v2)
    if(denom==0):
        return 0.0
    return float(np.dot(v1,v2)/denom)


# ---------------------------------------------------------------------------
# Save a memory
# ---------------------------------------------------------------------------
def save_memory(user_message, assistant_message):
    """Embed the conversation turn and store it in the database."""
    text = f"User: {user_message}\nAssistant: {assistant_message}"
    embedding = create_embedding(text)
    print(len(embedding))
 
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO memories (user_message, assistant_message, embedding) VALUES (?, ?, ?)",
        (user_message, assistant_message, json.dumps(embedding))
    )
    connection.commit()
    memory_id = cursor.lastrowid
    connection.close()
    return memory_id


# ---------------------------------------------------------------------------
# Search memories (semantic search)
# ---------------------------------------------------------------------------
def search_semantic_memories(query, top_k=3, threshold=0):
    """Return the top_k most similar memories to the query."""
    query_embedding = create_embedding(query)
 
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()
    cursor.execute(
        "SELECT id, user_message, assistant_message, embedding, created_at FROM memories"
    )
    rows = cursor.fetchall()
    connection.close()
 
    results = []
    for row in rows:
        memory_id, user_msg, assistant_msg, emb_json, created_at = row
        memory_embedding=json.loads(emb_json)
        score = cosine_similarity(query_embedding, memory_embedding)
        if score >= threshold:
            results.append({
                "id": memory_id,
                "user_message": user_msg,
                "assistant_message": assistant_msg,
                "created_at": created_at,
                "score": score,
            })
 
    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:top_k]



def save_semantic_memory(fact):
    connection=sqlite3.connect(DATABASE)
    cursor=connection.cursor()
    embedding=create_embedding(fact)
    cursor.execute(
            "INSERT INTO memories (user_message, assistant_message, embedding) VALUES (?, ?, ?)",
            (fact, "", json.dumps(embedding))
        )
    connection.commit()
    # memory_id = cursor.lastrowid
    connection.close()
    # return memory_id




def format_memories_for_prompt(memories):
    """Turn search results into text you can paste into a system prompt."""
    if not memories:
        return ""
    lines = ["Relevant past conversations:"]
    for m in memories:
        lines.append(f"- User: {m['user_message']}\n  Assistant: {m['assistant_message']}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------
def get_all_memories():
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()
    cursor.execute(
        "SELECT id, user_message, assistant_message, created_at FROM memories ORDER BY id"
    )
    rows = cursor.fetchall()
    connection.close()
    return [
        {"id": r[0], "user_message": r[1], "assistant_message": r[2], "created_at": r[3]}
        for r in rows
    ]


def delete_memory(memory_id):
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()
    cursor.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
    connection.commit()
    connection.close()
 
 
def clear_memories():
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()
    cursor.execute("DELETE FROM memories")
    connection.commit()
    connection.close()


if __name__=="__main__":


    create_database()


    save_memory("My name is Nishkarsh and I live in Indore.",
                "Nice to meet you, Rahul! Indore is a great city.")

    save_memory("I love playing cricket on weekends.",
                "Cricket is a fun way to stay active!")

    save_memory("I work as a software engineer at a startup.",
                "That sounds exciting! Startups offer a lot of learning.")

    save_memory("My favorite food is poha and jalebi.",
                "Poha and jalebi is a classic Indore breakfast!")

    save_memory("I am learning Python and AI these days.",
                "Great choice! Python is perfect for building AI projects.")


    result=search_semantic_memories("what is my name")

    print("\n Relevant Memories")
    print("-------------------------")


    for h in result:
            print(f"[{h['score']:.3f}] {h['user_message']}  ->  {h['assistant_message']}")
    
    print(format_memories_for_prompt(result))


    