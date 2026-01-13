from tools.intent_tool import intent_classifier_tool
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent

def build_intent_agent():
    """
    Returns a langchain agent that has access to the intent classifier tool.
    """
    llm = ChatOpenAI(model="gpt-4.1-mini", temperature=0)
    tools = [intent_classifier_tool]

    agent = create_agent(llm, tools=tools)

    return agent