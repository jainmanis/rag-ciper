from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config import OPENAI_API_KEY

def synthesize_answer(user_query: str, retrieved_docs: list, chat_history: str, on_step=None):
    """
    Generate answer from retrieved chunks
    """
    llm = ChatOpenAI(
        model="gpt-4.1-mini",
        temperature=0
    )

    # Combine retrieved chunks into a single string
    context_str = ""
    for i, doc in enumerate(retrieved_docs, 1):
        chunk_type = doc.metadata.get("chunk_type", "unknown")
        name = doc.metadata.get("recipe_name", "")
        source_url = doc.metadata.get("source_url", "")
        video_url = doc.metadata.get("video_url", "")
        content = doc.page_content
        
        context_str += f"---\nChunk {i} (type: {chunk_type}, recipe: {name}, source_url: {source_url}"

        if video_url:
            context_str += f", video_url: {video_url}"

        context_str += f"):\n{content}\n"

    on_step("Final Step --> Calling LLM with Content: " + context_str)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful recipe assistant."),
        ("human", """User query: {user_query}

Chat history:
{chat_history}

Context:
{context_str}

Instructions:
- Use only the context above
- Do NOT invent recipe steps or quantities.         
- Recommend up to 3 recipes in order of relevance.
- Include name, Source URL, cookTime, ingredients, video URL if available and step-by-step instructions for each recipe
- If there are no cooking instructions in the context, respond with "See source link for the complete instructions."         
- If no relevant recipe is found, respond with "No relevant recipe found in the context."
- Explain why it matches
- Return JSON as described
""")
    ])
    
    messages = prompt.format_messages(user_query=user_query, context_str=context_str, chat_history=chat_history)

    response = llm.invoke(messages)

    return response.content