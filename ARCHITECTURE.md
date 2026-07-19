# 🏗️ Architecture & System Design

Comprehensive technical documentation of the Research Agent system architecture, data flow, and component interactions.

---

## Table of Contents

1. [System Architecture](#system-architecture)
2. [Component Overview](#component-overview)
3. [Data Flow Diagrams](#data-flow-diagrams)
4. [Agent Workflow](#agent-workflow)
5. [Module Details](#module-details)
6. [Database & Storage](#database--storage)
7. [API Design](#api-design)
8. [Error Handling](#error-handling)
9. [Performance Optimization](#performance-optimization)

---

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     PRESENTATION LAYER                      │
│                    (Streamlit Frontend)                     │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  • Query Input Form                                  │  │
│  │  • Depth Selection (Low/Medium/High)                │  │
│  │  • File Upload Manager                             │  │
│  │  • Report Display & Export UI                      │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬─────────────────────────────────────┘
                         │ HTTP/REST (Async)
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                        │
│                    (FastAPI Backend)                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  POST /research      - Main research endpoint        │  │
│  │  POST /export        - Multi-format export           │  │
│  │  GET /              - Health check                   │  │
│  │  CORS Middleware    - Cross-origin support          │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬─────────────────────────────────────┘
                         │ Process Orchestration
                         ↓
┌─────────────────────────────────────────────────────────────┐
│               ORCHESTRATION LAYER (LangGraph)              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           Agent State Graph (Directed)               │  │
│  │                                                      │  │
│  │  START → PLANNER → RESEARCHER → ANALYST →          │  │
│  │          WRITER → JUDGE → END                       │  │
│  │                                                      │  │
│  │  • State management                                 │  │
│  │  • Error recovery                                   │  │
│  │  • Conditional routing                             │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────┬──────────────────────┬────────────────────┘
                 │                      │
                 ↓                      ↓
    ┌────────────────────┐  ┌──────────────────────┐
    │   LOGIC LAYER      │  │  DATA ACCESS LAYER   │
    ├────────────────────┤  ├──────────────────────┤
    │ • Agent Functions  │  │ • RAG Vector Store   │
    │ • LLM Clients      │  │ • Embeddings Engine  │
    │ • Search Tools     │  │ • Document Indexing │
    │ • Export Engines   │  │ • FAISS Index        │
    └────────────────────┘  └──────────────────────┘
                 │                      │
        ┌────────┴──────────────────────┴────────┐
        ↓                                         ↓
┌──────────────────────────┐  ┌──────────────────────────┐
│   EXTERNAL SERVICES      │  │   LOCAL RESOURCES        │
├──────────────────────────┤  ├──────────────────────────┤
│ • OpenRouter LLMs        │  │ • HuggingFace Models     │
│ • Tavily Web Search      │  │ • FAISS Vector DB        │
│ • LangSmith Tracing      │  │ • Local File System      │
└──────────────────────────┘  └──────────────────────────┘
```

---

## Component Overview

### 1. Frontend (Streamlit UI)
**File:** `frontend/app.py`

**Responsibilities:**
- Render user interface with Teal-Blue gradient design
- Accept research queries and depth selection
- Handle file uploads
- Display research reports
- Provide export functionality

**Key Components:**
```python
- Header Section        # Title & description
- Research Form        # Query input + depth selection
- File Uploader        # Document upload
- Results Display      # Report rendering
- Export Manager       # Format selection & download
```

---

### 2. Backend (FastAPI Server)
**File:** `backend/main.py`

**Responsibilities:**
- HTTP request handling
- Request validation
- Orchestrate research pipeline
- Generate exports
- Error management

**Endpoints:**
```
POST /research          # Main research endpoint
POST /export            # Export in multiple formats
GET /                   # Health check
```

---

### 3. Agent Orchestration (LangGraph)
**File:** `backend/agents.py`

**Responsibilities:**
- Define agent nodes
- Manage state transitions
- Execute research pipeline
- Handle agent communication

**Agent Nodes:**
```
1. planner      - Create research strategy
2. researcher   - Execute searches
3. analyst      - Analyze results
4. writer       - Generate report
5. judge        - Score quality
```

---

### 4. LLM Integration (LangChain)
**Files:** `backend/llm.py`, `backend/config.py`

**Responsibilities:**
- Initialize LLM clients
- Manage API credentials
- Handle model routing
- Temperature & token management

**Models:**
```
Planner:      openai/gpt-4o-mini
Retriever:    openai/gpt-4o-mini
Analyst:      anthropic/claude-3-haiku
Writer:       openai/gpt-4o
Judge:        openai/gpt-4o-mini
```

---

### 5. Search Tools
**File:** `backend/tools.py`

**Responsibilities:**
- Tavily web search integration
- Query optimization
- Result filtering

**Functions:**
```python
class TavilySearch:
    - search()       # Web search with depth control
    - handle()       # Error recovery
```

---

### 6. Document Analysis (RAG)
**File:** `backend/rag.py`

**Responsibilities:**
- Vector store creation
- Document chunking
- Similarity search
- Embedding management

**Functions:**
```python
- create_vector_store()     # Initialize FAISS with documents
- search_documents()        # Query vector store
- save_index()             # Persist vector store
- load_index()             # Load saved index
```

---

### 7. Embeddings
**File:** `backend/embeddings.py`

**Responsibilities:**
- Initialize embedding models
- Fallback embedding provider
- Document & query encoding

**Provider:**
```
Primary:  HuggingFace (sentence-transformers)
Fallback: Simple length-based fallback
```

---

### 8. Export Engine
**File:** `backend/export.py`

**Responsibilities:**
- Multi-format export
- Timestamp management
- File generation

**Formats:**
```
- JSON       → Structured data
- CSV        → Spreadsheet
- Markdown   → Formatted text
- TXT        → Plain text
- HTML       → Styled web page
```

---

## Data Flow Diagrams

### Request-Response Flow

```
┌─────────────┐
│   USER      │
└──────┬──────┘
       │ 1. Enter query + depth
       ↓
┌─────────────────────┐
│  Streamlit Frontend │
└──────┬──────────────┘
       │ 2. POST /research
       │    (query, depth, files)
       ↓
┌─────────────────────┐
│   FastAPI Server    │
│ ┌─────────────────┐ │
│ │ 2a. Validate   │ │
│ │ 2b. Parse docs │ │
│ └─────────────────┘ │
└──────┬──────────────┘
       │ 3. Initialize state
       ↓
┌──────────────────────────┐
│   LangGraph Executor     │
│ ┌────────────────────┐   │
│ │ 4. Planner Node    │   │
│ │ → Strategy creation│   │
│ └─────────┬──────────┘   │
│           │              │
│ ┌─────────▼──────────┐   │
│ │ Researcher Node    │   │
│ │ → Web search       │   │
│ │ → Doc search       │   │
│ └─────────┬──────────┘   │
│           │              │
│ ┌─────────▼──────────┐   │
│ │ Analyst Node       │   │
│ │ → Analysis         │   │
│ └─────────┬──────────┘   │
│           │              │
│ ┌─────────▼──────────┐   │
│ │ Writer Node        │   │
│ │ → Report generation│   │
│ └─────────┬──────────┘   │
│           │              │
│ ┌─────────▼──────────┐   │
│ │ Judge Node         │   │
│ │ → Scoring (0-10)   │   │
│ └─────────┬──────────┘   │
└──────────┬────────────────┘
           │ 5. Return result
           ↓
┌─────────────────────┐
│   FastAPI Server    │
│ ┌─────────────────┐ │
│ │ Store in session│ │
│ │ Return JSON     │ │
│ └─────────────────┘ │
└──────┬──────────────┘
       │ 6. JSON response
       ↓
┌─────────────────────┐
│  Streamlit Frontend │
│ ┌─────────────────┐ │
│ │ Display report  │ │
│ │ Show score      │ │
│ │ Ready to export │ │
│ └─────────────────┘ │
└──────┬──────────────┘
       │ 7. User selects format
       ↓
┌─────────────────────┐
│  Streamlit Frontend │
│ POST /export        │
└──────┬──────────────┘
       │
       ↓
┌─────────────────────┐
│   Export Engine     │
│ • Format conversion │
│ • File generation   │
└──────┬──────────────┘
       │ 8. Download file
       ↓
┌─────────────┐
│     USER    │ ← File saved
└─────────────┘
```

---

### Research Pipeline Flow

```
INPUT: query="Indian population"
       depth="medium"
       documents=[]

    ↓

┌─────────────────────────────────┐
│ 1. PLANNER AGENT               │
├─────────────────────────────────┤
│ Prompt:                         │
│ "Create search strategy for     │
│  Indian population query"       │
│                                 │
│ LLM: gpt-4o-mini               │
│ Temp: 0.3                      │
│                                 │
│ Output:                         │
│ state["plan"] = "Search for:    │
│  - Demographics                 │
│  - Growth trends               │
│  - Regional distribution"      │
└─────────────────────────────────┘

    ↓

┌─────────────────────────────────┐
│ 2. RESEARCHER AGENT            │
├─────────────────────────────────┤
│ Tavily Search:                 │
│  query="Indian population"     │
│  max_results=5 (medium depth)  │
│                                 │
│ RAG Search (if docs):         │
│  k=3 (medium depth)           │
│                                 │
│ Output:                         │
│ state["search_results"] = [    │
│  {title: "...", content: "..."},
│  ...                           │
│ ]                              │
│ state["doc_results"] = [...]   │
└─────────────────────────────────┘

    ↓

┌─────────────────────────────────┐
│ 3. ANALYST AGENT               │
├─────────────────────────────────┤
│ Prompt: Extract key findings   │
│ from web + doc results         │
│                                 │
│ LLM: claude-3-haiku            │
│ Temp: 0.2                      │
│                                 │
│ Context: 4000 chars web +      │
│          4000 chars docs       │
│                                 │
│ Output:                         │
│ state["analysis"] = "Key       │
│  findings with citations..."  │
└─────────────────────────────────┘

    ↓

┌─────────────────────────────────┐
│ 4. WRITER AGENT                │
├─────────────────────────────────┤
│ Prompt: Write structured       │
│ report with analysis           │
│                                 │
│ LLM: gpt-4o                    │
│ Temp: 0.4                      │
│                                 │
│ Process:                        │
│ 1. Generate formatted report   │
│ 2. Append citations section    │
│                                 │
│ Output Format:                 │
│ ## Summary                     │
│ ## Key Findings               │
│ ## Sources & Citations        │
│ - [WEB_1]: Title + URL        │
│ - [DOC_1]: Document + snippet │
│                                 │
│ Output:                         │
│ state["report"] = full report │
│  with citations appended       │
└─────────────────────────────────┘

    ↓

┌─────────────────────────────────┐
│ 5. JUDGE AGENT                 │
├─────────────────────────────────┤
│ Prompt: Score report 0-10 on   │
│ accuracy, citations, complete. │
│                                 │
│ LLM: gpt-4o-mini              │
│ Temp: 0.0 (deterministic)     │
│                                 │
│ Output Format: NUMBER ONLY     │
│                                 │
│ Output:                         │
│ state["score"] = 7.5           │
└─────────────────────────────────┘

    ↓

OUTPUT: {
  "report": "# Research Report...",
  "score": 7.5,
  "depth": "medium"
}
```

---

## Agent Workflow

### State Graph Structure

```
StateGraph(AgentState)
    │
    ├── Nodes:
    │   ├── planner(state) → return {**state, "plan": ...}
    │   ├── researcher(state) → return {**state, "search_results": ..., "doc_results": ...}
    │   ├── analyst(state) → return {**state, "analysis": ...}
    │   ├── writer(state) → return {**state, "report": ...}
    │   └── judge(state) → return {**state, "score": ...}
    │
    ├── Edges:
    │   ├── START → planner
    │   ├── planner → researcher
    │   ├── researcher → analyst
    │   ├── analyst → writer
    │   ├── writer → judge
    │   └── judge → END
    │
    └── Entry Point: planner
```

### AgentState TypedDict

```python
class AgentState(TypedDict):
    query: str              # User's research query
    plan: str               # Strategy from planner
    search_results: list    # Web search results
    doc_results: list       # Document search results
    analysis: str           # Analysis from analyst
    report: str             # Final report from writer
    score: float            # Quality score (0-10)
    has_documents: bool     # Whether docs were uploaded
    vectorstore: object     # FAISS vector store
    depth: str              # Research depth level
    search_k: int           # Number of web results
    doc_k: int              # Number of doc results
    citations: list         # Source citations [web_1, doc_1, etc.]
```

---

## Module Details

### backend/main.py

**Key Functions:**

```python
def configure_environment():
    """Set up LangSmith tracing environment variables"""
    - LANGCHAIN_TRACING_V2 = "true"
    - LANGCHAIN_API_KEY
    - LANGCHAIN_PROJECT

@app.post("/research")
def research(
    query: str,
    documents: List[UploadFile],
    depth: str = "medium"
):
    """
    1. Parse uploaded documents
    2. Create vector store
    3. Configure depth parameters
    4. Initialize state
    5. Execute graph
    6. Return results
    """

@app.post("/export")
def export_report(
    query: str,
    report: str,
    score: float,
    depth: str,
    format: str
):
    """
    1. Validate format
    2. Call appropriate exporter
    3. Generate file
    4. Return as FileResponse
    """
```

---

### backend/agents.py

**Agent Functions:**

```python
def planner(state: AgentState):
    """
    Input: query
    Process: LLM creates search strategy
    Output: plan
    Model: gpt-4o-mini
    Temp: 0.3
    """

def researcher(state: AgentState):
    """
    Input: query, plan, depth settings
    Process: 
      1. Tavily web search (search_k results)
      2. RAG similarity search if docs (doc_k results)
      3. Build citations from sources (web_1, doc_1, etc.)
    Output: search_results, doc_results, citations
    """

def analyst(state: AgentState):
    """
    Input: search_results, doc_results, plan, citations
    Process: Analyze findings, extract key points with citation refs
    Output: analysis with [web_1], [doc_1] style references
    Model: claude-3-haiku
    Temp: 0.2
    """

def writer(state: AgentState):
    """
    Input: analysis, citations
    Process: 
      1. Structure analysis into report format
      2. Append full citations section
    Output: formatted report with "Sources & Citations" section
    Model: gpt-4o
    Temp: 0.4
    """

def judge(state: AgentState):
    """
    Input: report
    Process: Assess quality
    Output: score (0-10)
    Model: gpt-4o-mini
    Temp: 0.0
    Exception: Default score 5.0
    """
```

---

### backend/config.py

**Configuration Management:**

```python
@dataclass(frozen=True)
class Config:
    # API Keys
    openrouter_api_key: str
    openrouter_base_url: str
    tavily_api_key: str
    langsmith_api_key: str
    
    # Model Configuration
    planner_model: str
    retriever_model: str
    analyst_model: str
    writer_model: str
    judge_model: str
    
    # LLM Parameters
    default_temp: float (default: 0.3)
    judge_temp: float (default: 0.0)
    max_tokens: int (default: 4096)
    
    # Services
    embedding_model: str
    langsmith_project: str
```

---

### backend/rag.py

**Vector Store Operations:**

```python
def create_vector_store(documents: List[str]):
    """
    1. Create Document objects
    2. Split into chunks (500 tokens, 50 overlap)
    3. Generate embeddings (HuggingFace)
    4. Build FAISS index
    Return: FAISS vectorstore
    """

def search_documents(vectorstore, query, k):
    """
    1. Encode query
    2. Find k similar chunks
    3. Return Document objects
    """

def save_index(vectorstore, path):
    """Save FAISS index to disk"""

def load_index(path):
    """Load FAISS index from disk"""
```

---

## Database & Storage

### Vector Store (FAISS)

```
Document Input (Text)
    ↓
Chunking (500 chars, 50 overlap)
    ↓
Embedding (HuggingFace)
    ↓
FAISS Index Creation
    ↓
Similarity Search
    ↓
Retrieved Documents
```

**Index Structure:**
- Vector dimension: 384 (sentence-transformers/all-MiniLM-L6-v2)
- Distance metric: L2 (Euclidean)
- Serialization: numpy format
- Persistence: Local filesystem (optional)

---

## API Design

### Request/Response Examples

**POST /research**

Request:
```json
{
  "query": "Indian population demographics",
  "depth": "medium",
  "documents": [binary file data]
}
```

Response:
```json
{
  "report": "# Research Report: Indian Population\n\n## Summary\n...",
  "score": 7.5,
  "depth": "medium"
}
```

**POST /export**

Request:
```json
{
  "query": "Indian population demographics",
  "report": "# Research Report...",
  "score": 7.5,
  "depth": "medium",
  "format": "markdown"
}
```

Response:
```
Content-Type: text/markdown
Content-Disposition: attachment; filename=research_20240719_143022.md
[File content]
```

---

## Error Handling

### Error Categories

```
┌──────────────────────────────────┐
│     ERROR HANDLING FLOW           │
├──────────────────────────────────┤
│                                  │
│ INPUT VALIDATION ERRORS          │
│ ├─ Empty query                   │
│ ├─ Invalid depth level           │
│ └─ Malformed files               │
│        ↓                          │
│   Return 400 Bad Request         │
│                                  │
│ API ERRORS                       │
│ ├─ OpenRouter timeout            │
│ ├─ Tavily unavailable            │
│ └─ HuggingFace unavailable       │
│        ↓                          │
│   Fallback to FallbackLLM/Search │
│                                  │
│ PROCESSING ERRORS                │
│ ├─ LLM generation failure        │
│ ├─ Embedding failure             │
│ └─ Export format error           │
│        ↓                          │
│   Return 500 Internal Server     │
│                                  │
│ USER HANDLING                    │
│ ├─ Timeout → Try lower depth    │
│ ├─ Connection → Check backend   │
│ └─ Export failure → Retry       │
│                                  │
└──────────────────────────────────┘
```

### Fallback Mechanisms

```python
# LLM Fallback
class FallbackLLM:
    def invoke(prompt):
        return "LLM not configured. Set OPENROUTER_API_KEY"

# Search Fallback
if not self.client:
    return [{"title": "Tavily not configured", ...}]

# Embedding Fallback
class FallbackEmbeddings:
    def embed_query(text):
        return [float(len(text))]
```

---

## Performance Optimization

### Optimization Strategies

```
1. CACHING
   ├─ Session state (Streamlit)
   ├─ Vector store persistence
   └─ Model caching

2. ASYNC PROCESSING
   ├─ FastAPI async endpoints
   ├─ Concurrent LLM calls
   └─ Parallel search (web + doc)

3. RESOURCE MANAGEMENT
   ├─ Context length limits
   │  ├─ Web results: 4000 chars
   │  └─ Doc results: 4000 chars
   ├─ Token optimization
   │  └─ Max tokens: 4096
   └─ Batch processing
      └─ Embedding batching

4. DEPTH-BASED SCALING
   ├─ Low:    3-5 results  (~30s)
   ├─ Medium: 5-10 results (~60s)
   └─ High:   10+ results  (~120s)
```

### Response Time Breakdown (Medium Depth)

```
Operation                   Time    %
─────────────────────────────────────
Planner LLM call            8s      13%
Web Search (Tavily)         6s      10%
RAG Search (if docs)        4s      7%
Analyst LLM call            15s     25%
Writer LLM call             18s     30%
Judge LLM call              8s      13%
Export/Serialization        2s      3%
─────────────────────────────────────
Total                       ~60s    100%
```

---

## Security Considerations

### API Security

```
┌─────────────────────────────────┐
│    SECURITY MEASURES            │
├─────────────────────────────────┤
│                                 │
│ 1. CORS MIDDLEWARE              │
│    ├─ allow_origins: ["*"]      │
│    ├─ allow_credentials: True   │
│    └─ allow_methods: ["*"]      │
│                                 │
│ 2. INPUT VALIDATION             │
│    ├─ Query sanitization        │
│    ├─ File type checking        │
│    └─ Size limits               │
│                                 │
│ 3. API KEY MANAGEMENT           │
│    ├─ .env file (not committed) │
│    ├─ Environment variables     │
│    └─ No hardcoded keys         │
│                                 │
│ 4. ERROR MESSAGES               │
│    ├─ No sensitive data exposed │
│    ├─ Generic error responses   │
│    └─ Detailed logs locally     │
│                                 │
│ 5. RATE LIMITING                │
│    ├─ OpenRouter API limits     │
│    ├─ Tavily API limits         │
│    └─ Backend timeout (300s)    │
│                                 │
└─────────────────────────────────┘
```

---

## Deployment Considerations

### Production Checklist

```
□ Environment Configuration
  □ Set all API keys
  □ Configure models
  □ Set LangSmith project
  
□ Backend Setup
  □ Use production ASGI server (gunicorn)
  □ Enable HTTPS
  □ Configure logging
  □ Set up monitoring
  
□ Frontend Setup
  □ Update backend URL
  □ Enable caching
  □ Optimize assets
  
□ Infrastructure
  □ Database persistence
  □ Vector store backup
  □ API rate limiting
  □ Load balancing
  
□ Security
  □ Disable debug mode
  □ Enable authentication
  □ Set CORS appropriately
  □ Enable SSL/TLS
```

---

## Citations & Source Tracking

### Citation System

The Research Agent automatically tracks and includes citations for all sources:

**Citation Structure:**
```python
Citation = {
    "id": "web_1",                    # Unique identifier
    "source": "Title from Tavily",    # Source name
    "url": "https://...",             # URL (web only)
    "snippet": "First 200 chars...",  # Preview text
    "type": "web" | "document"        # Source type
}
```

**Citation Flow:**

```
1. Researcher Agent
   ├─ Collect web search results (Tavily)
   ├─ Collect document results (FAISS/RAG)
   └─ Build citations list [web_1, web_2, doc_1, ...]

2. Analyst Agent
   ├─ Receives citations reference
   ├─ Includes [web_1], [doc_1] refs in analysis
   └─ LLM instructed to use citation format

3. Writer Agent
   ├─ Takes analysis with citations
   ├─ Generates main report
   └─ Appends full "Sources & Citations" section

4. Frontend Display
   ├─ Shows report with citation references
   ├─ Lists all sources with URLs & snippets
   └─ Renders clickable links for web sources

5. Export
   ├─ Markdown: [WEB_1] as links
   ├─ JSON: Full citation objects included
   ├─ HTML: Styled citation section
   └─ TXT/CSV: Plain text citations
```

**Output Examples:**

Markdown Export:
```markdown
## Sources & Citations

- **[WEB_1]**: [Title](https://example.com)
  *Snippet of content...*

- **[DOC_1]**: Uploaded Document
  *Snippet from document...*
```

HTML Export:
```html
<h2>Sources & Citations</h2>
<ul>
  <li><strong>[WEB_1]</strong>: 
    <a href="https://...">Title</a></li>
  <li><strong>[DOC_1]</strong>: Uploaded Document</li>
</ul>
```

---

## Future Enhancements

```
┌─────────────────────────────────┐
│    ROADMAP FEATURES             │
├─────────────────────────────────┤
│                                 │
│ v1.1 - Enhanced Search          │
│ ├─ Multi-language support       │
│ ├─ Advanced filtering            │
│ └─ Source prioritization        │
│                                 │
│ v1.2 - Database Integration     │
│ ├─ Research history            │
│ ├─ Saved reports               │
│ └─ User preferences            │
│                                 │
│ v1.3 - Real-time Updates       │
│ ├─ WebSocket support           │
│ ├─ Streaming responses         │
│ └─ Live progress updates       │
│                                 │
│ v2.0 - Advanced Features        │
│ ├─ Custom agent configs        │
│ ├─ Batch processing            │
│ ├─ Multi-query research        │
│ └─ Comparative analysis        │
│                                 │
└─────────────────────────────────┘
```

---

## Conclusion

The Research Agent is built on a modular, scalable architecture that leverages:

- **LangGraph** for reliable agent orchestration
- **FastAPI** for high-performance API serving
- **Streamlit** for intuitive UI development
- **LangChain** for seamless LLM integration
- **FAISS** for efficient vector search

This design enables:
✅ Flexible depth control
✅ Multiple export formats
✅ Document-enhanced research
✅ Quality scoring
✅ Extensible agent pipeline

---

**Document Version:** 1.0  
**Last Updated:** 2026-07-19  
**Status:** Complete
