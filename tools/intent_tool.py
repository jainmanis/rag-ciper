from typing import List
from langchain_core.tools import tool
from rag.intent_classifier import classify_query_intents_llm

@tool
def intent_classifier_tool(query: str) -> List[str]:
    """Classifies a recipe-related query into multiple structured intents.
    Input: user query string
    Output: list of intents (e.g., ["ingredient", "constraints"])"""
    return classify_query_intents_llm(query)