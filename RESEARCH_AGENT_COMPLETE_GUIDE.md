# 🔬 Free Research Agent — Complete Guide (Your Setup)

> **Your keys: OpenRouter (LLM) + Tavily (search) + LangSmith (tracking)**
> **HuggingFace free models for RAG embeddings when documents uploaded**

---

# TABLE OF CONTENTS

1. [Quick Start](#part-1-quick-start)
2. [Your Setup](#part-2-your-setup)
3. [OpenRouter LLM](#part-3-openrouter)
4. [HuggingFace Embeddings for RAG](#part-4-huggingface-embeddings)
5. [Tavily Web Search](#part-5-tavily)
6. [LangSmith Tracking](#part-6-langsmith)
7. [Complete Agent Code](#part-7-agent-code)
8. [Project Files](#part-8-files)

---

---

# PART 1: QUICK START

```bash
# 1. Create project
mkdir research-agent && cd research-agent

# 2. Virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install everything
pip install -r requirements.txt

# 4. Set your keys
cp .env.example .env
# Edit .env:
#   OPENROUTER_API_KEY=sk-or-v1-your-key
#   TAVILY_API_KEY=tvly-your-key
#   LANGSMITH_API_KEY=ls-your-key

# 5. Run
python -m backend.main          # Terminal 1: Backend
streamlit run frontend/app.py  # Terminal 2: Frontend
```

---

---

# PART 2: YOUR SETUP

| Component | Tool | Cost | When Used |
|-----------|------|------|-----------|
| **LLM** | OpenRouter | Paid | Always — all agent reasoning |
| **Web Search** | Tavily | **Free** | When query needs current info |
| **Tracking** | LangSmith | **Free** | Always — traces every step |
| **Embeddings** | HuggingFace `all-MiniLM-L6-v2` | **Free** | When user uploads documents |
| **Vector Store** | FAISS-CPU | **Free** | When user uploads documents |
| **UI** | Streamlit | **Free** | Always |
| **API** | FastAPI | **Free** | Always |

**Flow:**
- No documents uploaded -> LLM (OpenRouter) + Tavily search
- Documents uploaded -> LLM (OpenRouter) + HuggingFace embeddings + FAISS retrieval + Tavily search

---

---

# PART 3: OPENROUTER LLM

```python
# backend/config.py
import os
from dataclasses import dataclass
from functools import lru_cache

@dataclass(frozen=True)
class Config:
    openrouter_api_key: str = os.environ["OPENROUTER_API_KEY"]
    openrouter_base_url: str = "https://openrouter.ai/api/v1"

    # Models per agent
    planner_model: str = "openai/gpt-4o-mini"
    retriever_model: str = "openai/gpt-4o-mini"
    analyst_model: str = "anthropic/claude-3.5-haiku"
    writer_model: str = "openai/gpt-4o"
    judge_model: str = "openai/gpt-4o-mini"

    default_temp: float = 0.3
    judge_temp: float = 0.0
    max_tokens: int = 4096

    # Tavily
    tavily_api_key: str = os.environ["TAVILY_API_KEY"]

    # LangSmith
    langsmith_api_key: str = os.environ["LANGSMITH_API_KEY"]
    langsmith_project: str = "research-agent"

    # HuggingFace Embeddings (free, local)
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    @classmethod
    def from_env(cls):
        return cls()

@lru_cache
def get_config():
    return Config.from_env()
```

```python
# backend/llm.py
from langchain_openai import ChatOpenAI
from config import get_config

config = get_config()

def get_llm(model: str = None, temperature: float = None):
    """Create LLM via OpenRouter."""
    return ChatOpenAI(
        model=model or config.planner_model,
        api_key=config.openrouter_api_key,
        base_url=config.openrouter_base_url,
        temperature=temperature if temperature is not None else config.default_temp,
        max_tokens=config.max_tokens,
    )
```

---

---

# PART 4: HUGGINGFACE EMBEDDINGS FOR RAG

> **Free, local, 22MB. Downloads once, runs on CPU.**

```python
# backend/embeddings.py
from langchain_huggingface import HuggingFaceEmbeddings
from config import get_config

config = get_config()

def get_embeddings():
    """Get free local embeddings for RAG."""
    return HuggingFaceEmbeddings(
        model_name=config.embedding_model,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )

# Usage
embeddings = get_embeddings()
query_vector = embeddings.embed_query("machine learning")
doc_vectors = embeddings.embed_documents(["doc1 text", "doc2 text"])
```

```python
# backend/rag.py
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

from embeddings import get_embeddings

def create_vector_store(documents: list[str]):
    """Create FAISS index from user-uploaded documents."""
    embeddings = get_embeddings()

    docs = [Document(page_content=t, metadata={"source": f"doc_{i}"}) 
            for i, t in enumerate(documents)]

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)

    vectorstore = FAISS.from_documents(chunks, embeddings)
    return vectorstore

def search_documents(vectorstore, query: str, k: int = 3):
    """Search user documents using free embeddings."""
    return vectorstore.similarity_search(query, k=k)

def save_index(vectorstore, path: str = "./faiss_index"):
    vectorstore.save_local(path)

def load_index(path: str = "./faiss_index"):
    embeddings = get_embeddings()
    return FAISS.load_local(path, embeddings, allow_dangerous_deserialization=True)
```

---

---

# PART 5: TAVILY WEB SEARCH

```python
# backend/tools.py
from tavily import TavilyClient
from config import get_config

config = get_config()

class TavilySearch:
    """Free AI-optimized web search."""

    def __init__(self):
        self.client = TavilyClient(api_key=config.tavily_api_key)

    def search(self, query: str, max_results: int = 5):
        return self.client.search(
            query=query,
            max_results=max_results,
            search_depth="advanced",
            include_answer=True,
            include_raw_content=True,
        )
```

---

---

# PART 6: LANGSMITH TRACKING

```python
# backend/main.py
import os

# Enable LangSmith tracing
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = os.environ["LANGSMITH_API_KEY"]
os.environ["LANGCHAIN_PROJECT"] = "research-agent"
```

---

---

# PART 7: COMPLETE AGENT CODE

```python
# backend/agents.py
from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from langchain_core.messages import SystemMessage, HumanMessage
from langchain.schema import Document

from llm import get_llm
from tools import TavilySearch
from rag import create_vector_store, search_documents
from config import get_config

config = get_config()

class AgentState(TypedDict):
    query: str
    plan: str
    search_results: list
    doc_results: list
    analysis: str
    report: str
    score: float
    has_documents: bool

def planner(state: AgentState):
    """Plan research steps."""
    llm = get_llm(config.planner_model, 0.3)
    prompt = [
        SystemMessage(content="You are a research planner. Given a query, output a concise search plan."),
        HumanMessage(content=f"Query: {state['query']}")
    ]
    return {**state, "plan": llm.invoke(prompt).content}

def researcher(state: AgentState):
    """Search web + user documents (if uploaded)."""
    tavily = TavilySearch()
    web_results = tavily.search(state["query"], max_results=5)

    doc_results = []
    if state.get("has_documents") and state.get("vectorstore"):
        doc_results = search_documents(state["vectorstore"], state["query"], k=3)

    return {
        **state,
        "search_results": web_results,
        "doc_results": doc_results
    }

def analyst(state: AgentState):
    """Analyze all findings."""
    llm = get_llm(config.analyst_model, 0.2)

    web = str(state["search_results"])[:4000]
    docs = str(state["doc_results"])[:4000]

    context = f"WEB: {web}\n\nDOCS: {docs}"

    prompt = [
        SystemMessage(content="Analyze the search results and user documents. Extract key findings with citations."),
        HumanMessage(content=f"Plan: {state['plan']}\n\n{context}")
    ]
    return {**state, "analysis": llm.invoke(prompt).content}

def writer(state: AgentState):
    """Generate final report."""
    llm = get_llm(config.writer_model, 0.4)
    prompt = [
        SystemMessage(content="Write a structured research report with Summary, Key Findings, and Sources."),
        HumanMessage(content=f"Analysis: {state['analysis']}")
    ]
    return {**state, "report": llm.invoke(prompt).content}

def judge(state: AgentState):
    """Score report quality."""
    llm = get_llm(config.judge_model, 0.0)
    prompt = [
        SystemMessage(content="Score this report 0-10 on accuracy, citations, completeness. Output ONLY a number."),
        HumanMessage(content=state["report"])
    ]
    try:
        score = float(llm.invoke(prompt).content.strip())
    except:
        score = 5.0
    return {**state, "score": score}

# Build graph
builder = StateGraph(AgentState)
builder.add_node("planner", planner)
builder.add_node("researcher", researcher)
builder.add_node("analyst", analyst)
builder.add_node("writer", writer)
builder.add_node("judge", judge)

builder.set_entry_point("planner")
builder.add_edge("planner", "researcher")
builder.add_edge("researcher", "analyst")
builder.add_edge("analyst", "writer")
builder.add_edge("writer", "judge")
builder.add_edge("judge", END)

graph = builder.compile()
```

---

---

# PART 8: PROJECT FILES

## requirements.txt

```
# =============================================================================
# Free Research Agent — Complete Dependencies (Your Setup)
# =============================================================================
# You have:
#   - OpenRouter (basic subscription) for LLM models
#   - Tavily (free API key) for web search
#   - LangSmith (free tier) for tracking
#   - HuggingFace free models for RAG embeddings (when docs uploaded)
# =============================================================================

# --- Web Framework ---
fastapi>=0.111.0
uvicorn[standard]>=0.30.0
python-multipart>=0.0.9

# --- UI ---
streamlit>=1.36.0

# --- LangChain & Orchestration ---
langchain>=0.2.0
langchain-community>=0.2.0
langchain-openai>=0.1.0
langchain-huggingface>=0.0.3
langgraph>=0.1.0

# --- MCP ---
mcp>=1.0.0

# --- OpenRouter ---
openai>=1.35.0

# --- LangSmith ---
langsmith>=0.1.0

# --- Tavily ---
tavily-python>=0.3.0

# --- HuggingFace (FREE local embeddings for RAG) ---
transformers>=4.41.0
accelerate>=0.30.0
sentence-transformers>=3.0.0
huggingface-hub>=0.23.0

# --- Web Search Fallback ---
duckduckgo-search>=6.0.0
beautifulsoup4>=4.12.0
requests>=2.32.0

# --- Vector Store ---
faiss-cpu>=1.8.0

# --- Document Processing ---
pypdf>=4.2.0
python-docx>=1.1.0
unstructured>=0.14.0
markdown>=3.6

# --- Data Processing ---
pandas>=2.2.0
numpy>=1.26.0

# --- Config ---
python-dotenv>=1.0.0
pydantic>=2.7.0
pydantic-settings>=2.2.0

# --- Logging ---
structlog>=24.1.0

# --- Utilities ---
tenacity>=8.3.0
aiofiles>=23.2.0
httpx>=0.27.0
```

## .env.example

```
# =============================================================================
# Your Setup: OpenRouter + Tavily + LangSmith + HuggingFace
# =============================================================================

# --- REQUIRED: OpenRouter (LLM models) ---
OPENROUTER_API_KEY=sk-or-v1-your-key-here

# --- REQUIRED: Tavily (web search) ---
TAVILY_API_KEY=tvly-your-key-here

# --- REQUIRED: LangSmith (tracking) ---
LANGSMITH_API_KEY=ls-your-key-here
LANGSMITH_PROJECT=research-agent
LANGSMITH_TRACING=true

# --- OpenRouter Config ---
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

# --- Models (OpenRouter) ---
PLANNER_MODEL=openai/gpt-4o-mini
RETRIEVER_MODEL=openai/gpt-4o-mini
ANALYST_MODEL=anthropic/claude-3.5-haiku
WRITER_MODEL=openai/gpt-4o
JUDGE_MODEL=openai/gpt-4o-mini

# --- Parameters ---
DEFAULT_TEMPERATURE=0.3
JUDGE_TEMPERATURE=0.0
MAX_TOKENS=4096

# --- HuggingFace Embeddings (FREE, local, for RAG) ---
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# --- Paths ---
CACHE_DIR=./cache
DB_PATH=./research.db
FAISS_INDEX_PATH=./faiss_index
RESEARCH_DATA_DIR=./research_data
LOGS_DIR=./logs

# --- Logging ---
LOG_LEVEL=INFO

# --- Security ---
MAX_INPUT_LENGTH=8000
MAX_REQUESTS_PER_MINUTE=60
```

---

> **End of Guide**
> 
> **Your setup:**
> - **LLM**: OpenRouter (paid API) — all reasoning, planning, writing
> - **Embeddings**: HuggingFace all-MiniLM-L6-v2 (free, local) — only when docs uploaded
> - **Search**: Tavily (free) — web search with citations
> - **Tracking**: LangSmith (free) — full observability
> 
> Good luck! 🚀
