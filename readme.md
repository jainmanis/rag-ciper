# RAG-ciper — Your intelligent recipes and ingredients assistant (Advanced RAG)

RAG-ciper is an **AI-powered recipe chatbot** built with **LangChain, ChromaDB, and Streamlit**.  
It uses **advanced Retrieval-Augmented Generation (RAG)** to combine dataset-grounded recipe discovery with **LLM general knowledge** for ingredients and substitutions.

This project demonstrates **RAG architecture**, including intent routing, metadata-aware retrieval, safety guardrails, and conversational memory.

---

## Key Features

- **Advanced RAG pipeline**
  - Semantic chunking (5 chunk types)
  - Metadata-driven retrieval with ChromaDB
  - Intent-based retriever routing
- **Hybrid answering**
  - RAG for recipe discovery
  - LLM general knowledge for ingredient info & substitutions
- **Conversational memory**
  - History-aware answer synthesis
- **Safety**
  - LLM-based prompt injection detection
- **Transparent UI**
  - Streamlit chat interface
  - RAG debug panel to show steps (intents, chunks, retrieval)

---

## Architecture (High Level)

```
User Query
 → Prompt Injection Guard
 → Query Type + Intent Classification
 → Retriever Routing
 → ChromaDB Vector Search
 → Answer Synthesis (with chat history)
 → Response
```

---

## Chunking Strategy

Recipes are split into **5 semantic chunk types**:

- `overview` — cuisine & theme
- `ingredients` — ingredient matching
- `instructions` — cooking methods
- `quick_facts` — time & dietary info
- `keywords` — semantic search

Chunk type is stored as metadata and used during retrieval.

---

## Example Queries

- “Show me recipes with eggplant”
- “What I can make with zucchine”
- “What is Basil?”
- “Is parmesan vegetarian?”
- “Substitute for butter”

---

## Run the App

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## Acknowledgements

* Turing College resources
* OpenAI
* LangChain Documents

---