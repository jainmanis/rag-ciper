from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from rag.retriever_router import retrieve_documents
from agent.intent_agent import build_intent_agent
from langchain_core.messages import AIMessage
from rag.answer_synthesizer import synthesize_answer
from rag.llm_retriever import is_prompt_injection_llm, answer_with_llm_knowledge
from config import OPENAI_API_KEY
import json
import re
import warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)

INTENT_TO_CHUNK_TYPES = {
    "overview": ["overview"],
    "ingredient": ["ingredients"],
    "instruction": ["instruction"],
    "quick_facts": ["quick_facts"],
    "keywords": ["keywords", "overview"]
}

RECIPE_QUERY_PATTERNS = [
    r"\bshow me\b",
    r"\bgive me\b",
    r"\bfind\b",
    r"\brecipes?\b",
    r"\bdishes?\b",
    r"\bmeals?\b"
]

INGREDIENT_INFO_PATTERNS = [
    r"\bwhat is\b",
    r"\btell me about\b",
    r"\bis\b.+\b(vegan|vegetarian|healthy)\b",
    r"\bbenefits of\b",
    r"\bnutrition(al)?\b"
]

SUBSTITUTION_PATTERNS = [
    r"\bsubstitute\b",
    r"\breplace\b",
    r"\balternative\b",
    r"\binstead of\b",
    r"\bwithout\b"
]

NUTRITION_PATTERNS = [
    r"\bcalories?\b",
    r"\bmany\b.+\bcalorie\b",
    r"\bcalorie content\b",
    r"\bnutrition(al)?\b",
    r"\bmacros?\b",
    r"\bnutritional value\b"
]

def map_intents_to_chunk_types(intents: list[str]) -> list[str]:
    chunk_types = set()
    for intent in intents:
        chunk_types.update(INTENT_TO_CHUNK_TYPES.get(intent, []))
    return list(chunk_types)

def classify_food_query(query: str) -> str:
    q = query.lower()

    
    for p in NUTRITION_PATTERNS:
        if re.search(p, q):
            return "nutrition_query"
    
    for p in RECIPE_QUERY_PATTERNS:
        if re.search(p, q):
            return "recipe_query"
    
    for p in SUBSTITUTION_PATTERNS:
        if re.search(p, q):
            return "ingredient_substitution"

    for p in INGREDIENT_INFO_PATTERNS:
        if re.search(p, q):
            return "ingredient_info"

    return "unknown"

def run_rag_retrieval(query: str, vectorstore_path: str = "./vectorstore/chroma", on_step=None):
    
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small", openai_api_key=OPENAI_API_KEY)

    # Load ChromaDB
    vectorstore = Chroma(
        persist_directory=vectorstore_path,
        embedding_function=embeddings,
        collection_name="recipe_collection"
    )

    on_step("Calling Agent (Intent Classification Tool)")

    intent_agent = build_intent_agent()
    agent_query = f"Classify the below '''{query}''' into multiple intents. Return only the list of intents without providing any explanations."
    agent_result = intent_agent.invoke({"messages": [{"role": "user", "content": agent_query}]})
    ai_messages = [msg for msg in agent_result['messages'] if isinstance(msg, AIMessage)]
    agent_response = ai_messages[-1].content

    on_step("Tool response: " + agent_response)

    try:
        intents = json.loads(agent_response)
    except Exception:
        intents = agent_response if isinstance(agent_response, list) else ["keywords"]

    chunk_types = map_intents_to_chunk_types(intents)
    on_step("Mapped Intents to chunk types: " + ", ".join(chunk_types))

    docs = retrieve_documents(
        vectorstore=vectorstore,
        query=query,
        chunk_types=chunk_types,
        k_per_chunk=6,
        on_step=on_step
    )

    return docs

def answer_query(query: str, chat_history="", on_step=None) -> str:
    
    on_step("Checking query type")
    query_type = classify_food_query(query)
    on_step("Query type --> " + query_type)
    if query_type == "nutrition_query":
    
        on_step("Stopping - nutrition queries not supported")
        return "I can't handle that type of requests right now."
    elif query_type in ("ingredient_info", "ingredient_substitution", "nutrition_query"):
        # Use LLM knowledge
        on_step("Responsding using LLM knowledge without RAG")
        return answer_with_llm_knowledge(query, chat_history)
    else:
        # RAG retrieval
        on_step("Routing to RAG")
        retrieved_docs = run_rag_retrieval(query, on_step=on_step)

        on_step("Total Document retrieved from Vector Store: " + str(len(retrieved_docs)))

        on_step("Synthesizing final answer from retrieved documents...")
        return synthesize_answer(query, retrieved_docs, chat_history, on_step=on_step)

def check_for_prompt_injection(user_input: str, on_step=None) -> bool:            
    """
    Check for prompt injection
    """
    on_step("Checking for prompt injection...")
    result = is_prompt_injection_llm(user_input)
    return result["is_injection"]