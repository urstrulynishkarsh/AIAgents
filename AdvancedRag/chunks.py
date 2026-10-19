
# create chunks  of 200 size
def create_chunks(text,source,chunk_size=200,overlap=50):
    words=text.split()
    chunks=[]
    start=0
    chunkid=0
    while start<len(words):
        end=start+chunk_size
        chunk_text=" ".join(words[start:end])
        chunks.append({
            "text":chunk_text,
            "source":source,
            "chunk_id":chunkid
        })
        chunkid+=1
        start+=chunk_size-overlap
    return chunks


