import os
from typing import List

import uvicorn
from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from .agents import graph
from .config import get_config
from .rag import create_vector_store
from .export import get_export_content
from .cache import get_cache
from .guardrails import get_guardrails, get_cost_estimator, ResponseValidator
from .logging_system import get_logger


def configure_environment():
    config = get_config()
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_API_KEY"] = config.langsmith_api_key
    os.environ["LANGCHAIN_PROJECT"] = config.langsmith_project


configure_environment()

app = FastAPI(title="Research Agent")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health():
    return {"status": "ok", "message": "Research agent backend is running"}


@app.post("/research")
def research(
    query: str = Form(...),
    documents: List[UploadFile] = File(default=[]),
    depth: str = Form(default="medium"),
):
    """Research endpoint with guardrails and caching."""
    import time
    
    configure_environment()
    logger = get_logger()
    
    # Log request
    logger.log_agent_start("research_request", {"query": query, "depth": depth, "documents": len(documents)})
    request_start = time.time()
    
    # Initialize components
    guardrails = get_guardrails()
    cache = get_cache()
    cost_estimator = get_cost_estimator()
    
    # Validate query with guardrails
    is_valid, error_msg = guardrails.validate_query(query)
    if not is_valid:
        logger.log_query_blocked(query, error_msg)
        raise HTTPException(status_code=400, detail=f"Invalid query: {error_msg}")
    
    logger.log_validation("query_validation", True, f"Query accepted: {query[:50]}...")
    
    # Check cache for complete research result
    cache_key = f"{query}_{depth}_{len(documents)}"
    cached_result = cache.get("research", cache_key)
    if cached_result:
        logger.log_cache_hit("research_complete", cache_key)
        cached_result["from_cache"] = True
        cached_result["cache_stats"] = cache.get_cache_stats()
        request_duration = time.time() - request_start
        logger.log_agent_end("research_request", {"status": "cached"}, request_duration)
        return cached_result
    
    logger.log_cache_miss("research_complete", cache_key)
    
    # Process documents if provided
    uploaded_texts = []
    for upload in documents:
        try:
            content = upload.file.read().decode("utf-8", errors="ignore")
        except Exception:
            continue
        if content.strip():
            uploaded_texts.append(content)

    vectorstore = create_vector_store(uploaded_texts) if uploaded_texts else None

    # Adjust search depth parameters
    depth_config = {
        "low": {"search_k": 3, "doc_k": 2},
        "medium": {"search_k": 5, "doc_k": 3},
        "high": {"search_k": 10, "doc_k": 5},
    }
    config = depth_config.get(depth, depth_config["medium"])

    state = {
        "query": query,
        "plan": "",
        "search_results": [],
        "doc_results": [],
        "analysis": "",
        "report": "",
        "score": 0.0,
        "has_documents": bool(uploaded_texts),
        "vectorstore": vectorstore,
        "depth": depth,
        "search_k": config["search_k"],
        "doc_k": config["doc_k"],
        "citations": [],
    }

    try:
        result = graph.invoke(state)
    except Exception as e:
        logger.log_error("graph_execution", e, {"query": query, "depth": depth})
        raise
    
    # Validate response quality
    report = result.get("report", "No report generated")
    is_valid_response, _ = ResponseValidator.validate_response(report)
    quality_score = ResponseValidator.calculate_quality_score(report)
    
    logger.log_validation("response_quality", is_valid_response, f"Quality score: {quality_score:.2f}")
    
    # Sanitize citations for JSON serialization
    citations = result.get("citations", [])
    safe_citations = []
    for citation in citations:
        try:
            url = str(citation.get("url", "")).strip() if citation.get("type") == "web" else None
            # Validate URL - should start with http:// or https://
            if url and not (url.startswith("http://") or url.startswith("https://")):
                url = ""
            
            source = str(citation.get("source", "")).strip()
            # Clean source if it contains method representation
            if "<" in source or "method" in source:
                source = "Article" if citation.get("type") == "web" else "Document"
            
            safe_citations.append({
                "id": str(citation.get("id", "")),
                "source": source or ("Article" if citation.get("type") == "web" else "Document"),
                "url": url if url else "",
                "snippet": str(citation.get("snippet", ""))[:200],
                "type": str(citation.get("type", ""))
            })
        except Exception as e:
            logger.log_error("citation_sanitize", e, {})
            continue
    
    response_data = {
        "report": report,
        "score": float(result.get("score", 0.0)),
        "depth": depth,
        "from_cache": False,
        "quality_score": float(quality_score),
        "cache_stats": cache.get_cache_stats(),
        "cost_estimate": cost_estimator.format_cost_estimate(),
        "citations": safe_citations,
    }
    
    # Cache the result
    cache.set("research", cache_key, response_data)
    guardrails.record_query(query)
    
    # Log completion
    request_duration = time.time() - request_start
    logger.log_agent_end("research_request", {"status": "success", "score": result.get("score", 0.0)}, request_duration)
    logger.print_summary()
    
    return response_data


@app.get("/stats")
def get_stats():
    """Get cache and guardrails statistics."""
    cache = get_cache()
    guardrails = get_guardrails()
    cost_estimator = get_cost_estimator()
    
    return {
        "cache": cache.get_cache_stats(),
        "guardrails": {
            "total_queries": len(guardrails.query_history),
            "blocked_queries": len(guardrails.blocked_queries),
            "query_stats": guardrails.token_stats,
        },
        "cost": {
            "total_estimated": cost_estimator.format_cost_estimate(),
            "breakdown": cost_estimator.get_cost_breakdown(),
        },
    }


@app.post("/cache/clear")
def clear_cache():
    """Clear all cache entries."""
    cache = get_cache()
    cache.clear_all()
    return {"status": "success", "message": "Cache cleared"}


@app.post("/cache/clear-expired")
def clear_expired_cache():
    """Clear only expired cache entries."""
    cache = get_cache()
    deleted = cache.clear_expired()
    return {"status": "success", "deleted": deleted}


@app.post("/export")
def export_report(
    query: str = Form(...),
    report: str = Form(...),
    score: float = Form(...),
    depth: str = Form(default="medium"),
    format: str = Form(default="json"),
):
    """Export research report in specified format."""
    try:
        content, filename, media_type = get_export_content(report, score, query, depth, format)
        
        # Save to temporary file and return
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{format}") as tmp:
            tmp.write(content)
            tmp_path = tmp.name
        
        return FileResponse(
            tmp_path,
            media_type=media_type,
            filename=filename,
        )
    except Exception as e:
        return {"error": str(e)}


@app.get("/logs")
def get_logs(component: str = None, log_type: str = None):
    """Get execution logs with optional filtering."""
    logger = get_logger()
    logs = logger.get_logs(component=component, log_type=log_type)
    
    return {
        "total_logs": len(logs),
        "logs": logs,
        "summary": logger.get_execution_summary()
    }


@app.get("/logs/summary")
def get_logs_summary():
    """Get execution summary with performance metrics."""
    logger = get_logger()
    summary = logger.get_execution_summary()
    
    return {
        "execution_summary": summary,
        "timestamp": __import__('datetime').datetime.now().isoformat()
    }


@app.post("/logs/export")
def export_logs(filename: str = "agent_logs.json"):
    """Export all logs to JSON file."""
    logger = get_logger()
    filepath = logger.export_logs(filename)
    
    if filepath:
        return FileResponse(
            filepath,
            media_type="application/json",
            filename=filename
        )
    else:
        return {"error": "Failed to export logs"}


@app.post("/logs/clear")
def clear_logs():
    """Clear all logs (for testing)."""
    logger = get_logger()
    logger.logs.clear()
    logger.execution_times.clear()
    
    return {"status": "success", "message": "All logs cleared"}


if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=False)
