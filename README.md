# 🔬 Research Agent - AI-Powered Research Platform

A sophisticated AI-driven research agent that autonomously performs comprehensive web and document research with multiple depth levels and exportable reports.

![Research Agent Banner](https://img.shields.io/badge/Status-Active-brightgreen) ![Python](https://img.shields.io/badge/Python-3.9%2B-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.111%2B-green) ![Streamlit](https://img.shields.io/badge/Streamlit-1.36%2B-red)

---

## ✨ Features

- 🤖 **AI-Powered Research** - LangGraph-based multi-agent orchestration
- 🎯 **Depth Control** - Low, Medium, and High research depth levels
- 📄 **Document Analysis** - Upload and analyze custom documents with RAG
- 🔍 **Web Search** - Real-time web search via Tavily API
- 📥 **Multiple Export Formats** - JSON, CSV, Markdown, TXT, HTML
- 🎨 **Beautiful UI** - Modern Streamlit interface with teal-blue gradient design
- 📊 **Quality Scoring** - AI-based report quality assessment
- 🚀 **Fast & Scalable** - Built on FastAPI with async support

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│           STREAMLIT FRONTEND (UI Layer)                 │
│  - Query Input, Depth Selection, File Upload            │
│  - Report Display, Export Functionality                 │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/REST
                     ↓
┌─────────────────────────────────────────────────────────┐
│        FASTAPI BACKEND (Application Layer)              │
│  - /research endpoint (query processing)                │
│  - /export endpoint (multi-format export)               │
│  - Request validation & error handling                  │
└────────────────────┬────────────────────────────────────┘
                     │ Orchestration
                     ↓
┌─────────────────────────────────────────────────────────┐
│     LANGGRAPH AGENT (AI Orchestration Layer)            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │ Planner  │→ │Researcher│→ │ Analyst  │              │
│  └──────────┘  └──────────┘  └──────────┘              │
│       ↓              ↓              ↓                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │ Writer   │→ │  Judge   │→ │  Output  │              │
│  └──────────┘  └──────────┘  └──────────┘              │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        ↓            ↓            ↓
   ┌─────────┐ ┌──────────┐ ┌─────────┐
   │ OpenAI  │ │  Tavily  │ │HuggingFace
   │  (LLM)  │ │ (Search) │ │(Embeddings)
   └─────────┘ └──────────┘ └─────────┘
```

---

## 📋 Project Structure

```
v1/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI app & endpoints
│   ├── agents.py            # LangGraph agent definitions
│   ├── config.py            # Configuration management
│   ├── llm.py               # LLM client initialization
│   ├── embeddings.py        # Embedding model setup
│   ├── rag.py               # Document vector store
│   ├── tools.py             # Search tools (Tavily)
│   └── export.py            # Multi-format export functions
├── frontend/
│   └── app.py               # Streamlit UI
├── .env                     # API keys & configuration
├── requirements.txt         # Python dependencies
├── README.md                # This file
└── ARCHITECTURE.md          # Detailed architecture & flow
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- API Keys (free tier):
  - [OpenRouter](https://openrouter.ai) - LLM access
  - [Tavily](https://tavily.com) - Web search
  - [LangSmith](https://smith.langchain.com) - (Optional) tracking

### Installation

1. **Clone or navigate to project:**
   ```bash
   cd v1
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup environment variables:**
   ```bash
   # Create .env file
   OPENROUTER_API_KEY=sk-or-v1-your-key-here
   TAVILY_API_KEY=tvly-your-key-here
   LANGSMITH_API_KEY=lsv2_your-key-here
   
   OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
   PLANNER_MODEL=openai/gpt-4o-mini
   RETRIEVER_MODEL=openai/gpt-4o-mini
   ANALYST_MODEL=anthropic/claude-3-haiku
   WRITER_MODEL=openai/gpt-4o
   JUDGE_MODEL=openai/gpt-4o-mini
   ```

### Running the Application

**Terminal 1 - Start Backend Server:**
```bash
python -m backend.main
# Uvicorn running on http://0.0.0.0:8000
```

**Terminal 2 - Start Frontend UI:**
```bash
streamlit run frontend/app.py
# Local URL: http://localhost:8501
```

---

## 💡 Usage Guide

### Basic Research

1. Enter your research query in the text area
2. Select research depth:
   - **Low**: Quick overview (3-5 results, ~30s)
   - **Medium**: Balanced search (5-10 results, ~60s)
   - **High**: Comprehensive (10+ results, ~120s)
3. (Optional) Upload documents for enhanced analysis
4. Click **"Run Research"**
5. View generated report with quality score

### Exporting Results

1. After research completes, scroll to "Download & Export"
2. Select export format:
   - **JSON** - Structured data
   - **CSV** - Spreadsheet compatible
   - **Markdown** - Formatted text
   - **TXT** - Plain text
   - **HTML** - Styled web page
3. Click **"Download Report"**

---

## 🔧 Configuration

### Environment Setup

1. **Copy the example file:**
   ```bash
   cp .env.example .env
   ```

2. **Configure in `.env` file:**
   
   **Backend Configuration (LLM Models & APIs):**
   ```bash
   # API Keys
   OPENROUTER_API_KEY=your_key_here
   TAVILY_API_KEY=your_key_here
   LANGSMITH_API_KEY=your_key_here
   
   # LLM Models
   PLANNER_MODEL=openai/gpt-4o-mini      # Planning (cheapest)
   ANALYST_MODEL=anthropic/claude-3-haiku # Analysis (good balance)
   WRITER_MODEL=openai/gpt-4o             # Report writing (quality)
   JUDGE_MODEL=openai/gpt-4o-mini         # Scoring (fast)
   ```

   **Frontend Configuration:**
   ```bash
   # Backend API URL
   BACKEND_URL=http://127.0.0.1:8000
   
   # For remote deployment:
   BACKEND_URL=http://your-server.com:8000
   ```

### Model Selection

The system uses multiple LLMs optimized for different tasks:

- **gpt-4o-mini**: Fast & cheap for planning/retrieval/scoring
- **gpt-4o**: Best quality for report generation
- **claude-3-haiku**: Excellent analysis with good cost balance

[See all available models on OpenRouter](https://openrouter.ai)

### Research Depth Parameters

Default depth levels in `backend/main.py`:
```python
depth_config = {
    "low":    {"search_k": 3,  "doc_k": 2},      # ~30s, quick overview
    "medium": {"search_k": 5,  "doc_k": 3},      # ~60s, recommended
    "high":   {"search_k": 10, "doc_k": 5},      # ~120s, comprehensive
}
```

To customize, modify the `depth_config` dictionary in the `/research` endpoint.

### Frontend-Backend Connection

The frontend automatically reads the backend URL from the `BACKEND_URL` environment variable:

```python
# In frontend/app.py
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
```

Change `BACKEND_URL` in `.env` to connect to a different backend server.

---

## 📊 Agent Flow

### Research Pipeline

```
1. PLANNER Agent
   - Analyzes query
   - Creates search strategy
   - Defines research plan

2. RESEARCHER Agent
   - Executes web search (Tavily)
   - Searches uploaded documents (RAG)
   - Collects raw results

3. ANALYST Agent
   - Analyzes search results
   - Extracts key findings
   - Cites sources properly

4. WRITER Agent
   - Structures analysis
   - Formats report
   - Adds context & insights

5. JUDGE Agent
   - Scores report (0-10)
   - Evaluates accuracy
   - Checks completeness
```

---

## 🔌 API Endpoints

### POST /research
Research endpoint with depth control.

**Request:**
```json
{
  "query": "string (required)",
  "depth": "low|medium|high (optional, default: medium)",
  "documents": "file upload (optional)"
}
```

**Response:**
```json
{
  "report": "string",
  "score": 7.5,
  "depth": "medium"
}
```

### POST /export
Export research results in multiple formats.

**Request:**
```json
{
  "query": "string",
  "report": "string",
  "score": 7.5,
  "depth": "medium",
  "format": "json|csv|markdown|txt|html"
}
```

**Response:** File download

---

## 🎨 UI Customization

### Color Palette

Edit the CSS in `frontend/app.py`:
```python
--color-light-teal: #A7D8D8
--color-teal: #5BBAD5
--color-dark-teal: #3B9FB5
--color-medium-blue: #2F6F8F
--color-dark-blue: #1B3F5C
```

### Styling

All CSS is embedded in `frontend/app.py` within the `st.markdown()` call with `<style>` tags.

---

## 🐛 Troubleshooting

### Issue: "504 Gateway Timeout"
- **Solution**: Increase timeout or use lower depth level
```bash
# In frontend/app.py, adjust timeout parameter
timeout=300  # seconds
```

### Issue: "OpenRouter API Error 404"
- **Solution**: Check model names in `.env`
- Valid models: `openai/gpt-4o-mini`, `anthropic/claude-3-haiku`

### Issue: "Cannot connect to backend"
- **Solution**: Ensure backend is running on port 8000
```bash
python -m backend.main
```

### Issue: "Cannot connect to backend"
- **Cause**: `BACKEND_URL` in `.env` is incorrect or backend service is down
- **Solution**: 
  1. Verify `BACKEND_URL` in `.env` matches your backend server address
  2. Ensure backend is running: `python -m backend.main`
  3. Check if firewall blocks the port
  4. Try connecting directly: `curl http://127.0.0.1:8000/stats`

### Issue: "Duplicate form key"
- **Solution**: Form key is unique - resolved in latest version

---

## 📦 Dependencies

**Core Framework:**
- FastAPI - Web framework
- Streamlit - UI framework
- LangGraph - Agent orchestration
- LangChain - LLM integration

**AI/ML:**
- OpenAI (via OpenRouter) - LLM models
- HuggingFace - Embeddings & transformers
- Tavily - Web search

**Data:**
- FAISS - Vector similarity search
- BeautifulSoup4 - Web scraping

---

## 🔐 Security Notes

- API keys stored in `.env` (never commit)
- `.env` should be in `.gitignore`
- All external API calls use HTTPS
- Input validation on all endpoints
- Error messages don't expose sensitive data

---

## 🤝 Contributing

Feel free to:
- Add new export formats
- Implement additional search tools
- Enhance UI components
- Optimize agent performance

---

## 📄 License

MIT License - Free to use and modify

---

## 📞 Support

For issues or questions:
1. Check [ARCHITECTURE.md](ARCHITECTURE.md) for detailed flow diagrams
2. Review error messages in terminal/logs
3. Verify API keys and configuration

---

## 🎯 Roadmap

- [ ] Multi-language support
- [ ] Real-time research updates
- [ ] Custom agent configurations
- [ ] Database persistence
- [ ] User authentication
- [ ] Advanced filtering & sorting
- [ ] Batch research processing
- [ ] API rate limiting

---

## 🏆 Credits

Built with:
- **OpenRouter** - LLM access
- **Tavily** - Web search
- **LangChain** - LLM framework
- **LangGraph** - Agent orchestration
- **Streamlit** - UI framework

---

**Last Updated:** 2026-07-19  
**Version:** 1.0.0
