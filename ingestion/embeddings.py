from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from pathlib import Path

def create_chroma_vectorstore(chunks, openai_api_key, persist_path="./vectorstore/chroma"):
    
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small", openai_api_key=openai_api_key)

    persist_dir = Path(persist_path)
    persist_dir.mkdir(parents=True, exist_ok=True)

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_path,
        collection_name="recipe_collection"
    )

    print(f"Chroma vector store saved at {persist_path} with total documents: {vectorstore._collection.count()}")

    return vectorstore