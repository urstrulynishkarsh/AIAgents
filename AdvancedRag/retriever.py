from embedding import create_embedding
import numpy as np


def cosine_similarity(vector1,vector2):
    v1=np.array(vector1,dtype=np.float32)
    v2=np.array(vector2,dtype=np.float32)
    denom=np.linalg.norm(v1)*np.linalg.norm(v2)
    if(denom==0):
        return 0.0
    return float(np.dot(v1,v2)/denom)


def semantic_search(query,chunks,top_k=5):
    query_embedding=create_embedding(query)
    results=[]

    for chunk in chunks:
        score=cosine_similarity(query_embedding,chunk["embedding"])

        results.append(
            {
                "text":chunk['text'],
                "source":chunk['source'],
                "chunk_id":chunk['chunkid'],
                "semantic_score":score
            }
        )
        results.sort(key=lambda item:item["semantic_score"],reverse=True)
    return results[:top_k]


# hybrid search=keyword search+semantic search


def keyword_score(query,text):
    query_words=set(query.lower().split())
    text_words=set(text.lower().split())

    if not query_words:
        return 0.0

    matches=query_words & text_words

    return len(matches)/len(query_words)


def hybrid_search(query,chunks,topk=5,semantic_weight=0.7,keyword_weight=0.3):
    query_embedding=create_embedding(query)
    results=[]
    for chunk in chunks:
        semantic=cosine_similarity(query_embedding,chunk["embedding"])
        keyword=keyword_score(query,chunk["text"])
        combined=(semantic*semantic_weight+keyword*keyword_weight)

        results.append({
            "text":chunk["text"],
            "source":chunk["source"],
            "chunk_id":chunk["chunk_id"],
           "semnatic_score":chunk["semantic_score"],
            "keyword_score":chunk["keyword_score"],
            "combined_score":combined
        })
        results.sort(key=lambda item:item["combined_score"],reverse=True)
    return results[:topk]




