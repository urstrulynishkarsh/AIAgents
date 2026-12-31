from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

loader=TextLoader(
    "python.txt",
    encoding="utf-8"
)

documents=loader.load()

splitter=RecursiveCharacterTextSplitter(chunk_size=300,chunk_overlap=50)
chunks=splitter.split_documents(documents)


from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

embeddings=OllamaEmbeddings(model="nomic-embed-text")
vector_Store=FAISS.from_documents(chunks,embeddings)

retriever=vector_Store.as_retriever()



