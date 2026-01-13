from typing import List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from rag.intent_schema import IntentOutput
import os
from dotenv import load_dotenv, find_dotenv
_ = load_dotenv(find_dotenv())



llm = ChatOpenAI(
    model="gpt-4.1-mini",
    api_key=os.getenv('OPENAI_API_KEY'),
    temperature=0
)

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        Classify the user's query into ALL relevant intents from the list below.

Available intents:
- overview: browsing or discovering recipes or cuisines
- ingredient: ingredient inclusion, exclusion, substitutions
- instruction: cooking methods, difficulty, techniques
- quick_facts: time, calories, vegetarian, servings
- keywords: vague or exploratory semantic search

Rules:
- Return 1 to 3 intents maximum
- Order intents by relevance (most relevant first)
- Return ONLY structured output
"""

    ),
    (
        "human",
        """Query: "{query}"
"""
    )
])

structured_llm = llm.with_structured_output(IntentOutput)

def classify_query_intents_llm(query: str) -> list[str]:
    try:

        result = structured_llm.invoke(
            prompt.format_prompt(query=query)
        )
        return result.intents

    except Exception:
        return rule_based_intent(query)

def rule_based_intent(query: str) -> List[str]:
    query = query.lower()
    intents = []

    if any(w in query for w in ["italian", "mexican", "indian", "thai", "chinese"]):
        intents.append("overview")

    if any(w in query for w in ["with", "without", "contains", "ingredient"]):
        intents.append("ingredient")

    if any(w in query for w in ["easy", "quick", "baking", "grilled", "fried"]):
        intents.append("instruction")

    if any(w in query for w in ["vegetarian", "vegan", "under", "minutes", "calories"]):
        intents.append("quick_facts")

    return intents or ["keywords"]