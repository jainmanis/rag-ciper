from typing import List
from langchain_community.vectorstores import Chroma

def retrieve_documents(
    vectorstore: Chroma,
    query: str,
    chunk_types: List[str],
    k_per_chunk: int = 6,
    on_step=None
):
    """
    Retrieve documents from multiple chunk types based on the query intents.
    """
    all_docs = []

    for chunk_type in chunk_types:
        retriever = vectorstore.as_retriever(
            search_kwargs={
                "k": k_per_chunk,
                "filter": {"chunk_type": chunk_type}
            }
        )
        
        docs = retriever.invoke(query)
        on_step(f"Retrieved {len(docs)} documents for chunk type: {chunk_type}")
        all_docs.extend(docs)
    return all_docs