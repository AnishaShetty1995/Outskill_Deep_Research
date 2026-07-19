from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, StateGraph

from .llm import get_llm
from .rag import search_documents
from .tools import TavilySearch
from .cache import get_cache
from .guardrails import get_cost_estimator
from .logging_system import get_logger


class AgentState(TypedDict):
    query: str
    plan: str
    search_results: list
    doc_results: list
    analysis: str
    report: str
    score: float
    has_documents: bool
    vectorstore: object
    depth: str
    search_k: int
    doc_k: int
    citations: list  # Track sources for citations


def planner(state: AgentState):
    from .config import get_config
    import time

    logger = get_logger()
    config = get_config()
    cache = get_cache()
    cost_estimator = get_cost_estimator()
    
    logger.log_agent_start("planner", {"query": state["query"]})
    start_time = time.time()
    
    # Check cache first
    cached_plan = cache.get("planner", state["query"])
    if cached_plan:
        logger.log_cache_hit("planner", state["query"])
        duration = time.time() - start_time
        logger.log_agent_end("planner", {"plan": cached_plan[:100]}, duration)
        return {**state, "plan": cached_plan}
    
    logger.log_cache_miss("planner", state["query"])
    
    llm = get_llm(config.planner_model, 0.3)
    prompt = [
        SystemMessage(content="You are a research planner. Given a query, output a concise search plan."),
        HumanMessage(content=f"Query: {state['query']}"),
    ]
    
    # Estimate costs
    plan_response = llm.invoke(prompt).content
    tokens_in = cost_estimator.estimate_tokens(state["query"])
    tokens_out = cost_estimator.estimate_tokens(plan_response)
    cost = cost_estimator.estimate_call_cost(
        config.planner_model,
        tokens_in,
        tokens_out
    )
    
    logger.log_api_call(config.planner_model, tokens_in, tokens_out, cost)
    
    # Cache the result
    cache.set("planner", state["query"], plan_response)
    
    duration = time.time() - start_time
    logger.log_agent_end("planner", {"plan": plan_response[:100]}, duration)
    
    return {**state, "plan": plan_response}


def researcher(state: AgentState):
    import time
    
    logger = get_logger()
    cache = get_cache()
    
    logger.log_agent_start("researcher", {"query": state["query"]})
    start_time = time.time()
    
    search_k = state.get("search_k", 5)
    
    # Check cache for web search results
    search_cache_key = f"{state['query']}_k{search_k}"
    cached_web = cache.get("web_search", search_cache_key)
    
    if cached_web:
        logger.log_cache_hit("web_search", search_cache_key)
        web_results = cached_web
        logger.log_search_results("web_search (cached)", len(web_results), state["query"])
    else:
        logger.log_cache_miss("web_search", search_cache_key)
        tavily = TavilySearch()
        web_results = tavily.search(state["query"], max_results=search_k)
        logger.log_search_results("web_search", len(web_results), state["query"])
        # Cache the results
        cache.set("web_search", search_cache_key, web_results)

    # Check cache for document search if available
    doc_results = []
    vectorstore = state.get("vectorstore")
    doc_k = state.get("doc_k", 3)
    
    if state.get("has_documents") and vectorstore:
        doc_cache_key = f"{state['query']}_k{doc_k}"
        cached_docs = cache.get("doc_search", doc_cache_key)
        
        if cached_docs:
            logger.log_cache_hit("doc_search", doc_cache_key)
            doc_results = cached_docs
            logger.log_search_results("doc_search (cached)", len(doc_results), state["query"])
        else:
            logger.log_cache_miss("doc_search", doc_cache_key)
            doc_results = search_documents(vectorstore, state["query"], k=doc_k)
            logger.log_search_results("doc_search", len(doc_results), state["query"])
            # Cache the results
            cache.set("doc_search", doc_cache_key, doc_results)

    duration = time.time() - start_time
    logger.log_agent_end("researcher", {"web_results": len(web_results), "doc_results": len(doc_results)}, duration)

    # Build citations from search results - ensure JSON serializable
    citations = []
    
    try:
        # Add web search citations
        for idx, result in enumerate(web_results, 1):
            try:
                # Results should be clean dicts from TavilySearch._clean_result()
                title = result.get("title", "Untitled") if isinstance(result, dict) else "Untitled"
                url = result.get("url", "") if isinstance(result, dict) else ""
                content = result.get("content", "") if isinstance(result, dict) else ""
                
                # Final validation - ensure no method representations
                title = str(title).strip() if title and "<method" not in str(title) else "Article"
                url = str(url).strip() if url else ""
                snippet = str(content).strip()[:200] if content else ""
                
                citation = {
                    "id": f"web_{idx}",
                    "source": title,
                    "url": url,
                    "snippet": snippet,
                    "type": "web"
                }
                citations.append(citation)
            except Exception as e:
                logger.log_error("citation_build_web", e, {"idx": idx})
                citations.append({
                    "id": f"web_{idx}",
                    "source": "Article",
                    "url": "",
                    "snippet": "",
                    "type": "web"
                })
                continue
        
        # Add document citations
        for idx, result in enumerate(doc_results, 1):
            try:
                # Handle both Document objects and dicts
                if hasattr(result, 'metadata') and hasattr(result, 'page_content'):
                    # LangChain Document
                    source = result.metadata.get("source", "Uploaded Document") if hasattr(result.metadata, 'get') else "Uploaded Document"
                    snippet = str(result.page_content)[:200]
                else:
                    # Dict format
                    source = result.get("metadata", {}).get("source", "Uploaded Document") if isinstance(result, dict) else "Uploaded Document"
                    snippet = str(result.get("page_content", ""))[:200] if isinstance(result, dict) else ""
                
                source = str(source).strip() if source else "Uploaded Document"
                snippet = str(snippet).strip() if snippet else ""
                
                citation = {
                    "id": f"doc_{idx}",
                    "source": source,
                    "snippet": snippet,
                    "type": "document"
                }
                citations.append(citation)
            except Exception as e:
                logger.log_error("citation_build_doc", e, {"idx": idx})
                citations.append({
                    "id": f"doc_{idx}",
                    "source": "Uploaded Document",
                    "snippet": "",
                    "type": "document"
                })
                continue
    except Exception as e:
        logger.log_error("citations_build", e, {"web_count": len(web_results), "doc_count": len(doc_results)})

    return {**state, "search_results": web_results, "doc_results": doc_results, "citations": citations}


def analyst(state: AgentState):
    from .config import get_config
    import time

    logger = get_logger()
    config = get_config()
    cache = get_cache()
    cost_estimator = get_cost_estimator()
    
    logger.log_agent_start("analyst", {"query": state["query"]})
    start_time = time.time()
    
    # Check cache first (using analysis of query + plan as key)
    analysis_cache_key = f"{state['query']}_{state.get('plan', '')[:100]}"
    cached_analysis = cache.get("analyst", analysis_cache_key)
    if cached_analysis:
        logger.log_cache_hit("analyst", analysis_cache_key)
        duration = time.time() - start_time
        logger.log_agent_end("analyst", {"analysis": cached_analysis[:100]}, duration)
        return {**state, "analysis": cached_analysis}
    
    logger.log_cache_miss("analyst", analysis_cache_key)
    
    llm = get_llm(config.analyst_model, 0.2)
    web = str(state["search_results"])[:4000]
    docs = str(state["doc_results"])[:4000]
    context = f"WEB: {web}\n\nDOCS: {docs}"
    
    # Build citations reference for analyst
    citations_ref = "\n".join([
        f"[{c['id']}] {c['source']}" 
        for c in state.get("citations", [])
    ])
    
    prompt = [
        SystemMessage(content="Analyze the search results and user documents. Extract key findings with citations using [web_1], [doc_1] format."),
        HumanMessage(content=f"Plan: {state['plan']}\n\nAvailable Sources:\n{citations_ref}\n\n{context}"),
    ]
    
    analysis_response = llm.invoke(prompt).content
    
    # Estimate costs
    tokens_in = cost_estimator.estimate_tokens(context)
    tokens_out = cost_estimator.estimate_tokens(analysis_response)
    cost = cost_estimator.estimate_call_cost(
        config.analyst_model,
        tokens_in,
        tokens_out
    )
    logger.log_api_call(config.analyst_model, tokens_in, tokens_out, cost)
    
    # Cache the result
    cache.set("analyst", analysis_cache_key, analysis_response)
    
    duration = time.time() - start_time
    logger.log_agent_end("analyst", {"analysis": analysis_response[:100]}, duration)
    
    return {**state, "analysis": analysis_response}


def writer(state: AgentState):
    from .config import get_config
    import time

    logger = get_logger()
    config = get_config()
    cache = get_cache()
    cost_estimator = get_cost_estimator()
    
    logger.log_agent_start("writer", {"query": state["query"]})
    start_time = time.time()
    
    # Check cache first
    writer_cache_key = f"{state['query']}_{state.get('analysis', '')[:100]}"
    cached_report = cache.get("writer", writer_cache_key)
    if cached_report:
        logger.log_cache_hit("writer", writer_cache_key)
        duration = time.time() - start_time
        logger.log_agent_end("writer", {"report": cached_report[:100]}, duration)
        return {**state, "report": cached_report}
    
    logger.log_cache_miss("writer", writer_cache_key)
    
    llm = get_llm(config.writer_model, 0.4)
    
    # Build citations section
    citations = state.get("citations", [])
    citations_section = "\n".join([
        f"- [{c['id']}] {c['source']}"
        for c in citations
    ]) if citations else "No sources available"
    
    prompt = [
        SystemMessage(content="Write a structured research report with Summary, Key Findings, and Sources. Include citation references [web_1], [doc_1] etc."),
        HumanMessage(content=f"Analysis: {state['analysis']}\n\nSources:\n{citations_section}"),
    ]
    
    report_response = llm.invoke(prompt).content
    
    # Append full citations section to report
    citations_full = "\n\n## Sources & Citations\n"
    for citation in citations:
        if citation['type'] == 'web':
            citations_full += f"- **{citation['id'].upper()}**: [{citation['source']}]({citation['url']})\n"
            if citation.get('snippet'):
                citations_full += f"  *{citation['snippet']}*\n\n"
        else:
            citations_full += f"- **{citation['id'].upper()}**: {citation['source']}\n"
            if citation.get('snippet'):
                citations_full += f"  *{citation['snippet']}*\n\n"
    
    report_with_citations = report_response + citations_full
    
    # Estimate costs
    tokens_in = cost_estimator.estimate_tokens(state['analysis'])
    tokens_out = cost_estimator.estimate_tokens(report_with_citations)
    cost = cost_estimator.estimate_call_cost(
        config.writer_model,
        tokens_in,
        tokens_out
    )
    logger.log_api_call(config.writer_model, tokens_in, tokens_out, cost)
    
    # Cache the result
    cache.set("writer", writer_cache_key, report_with_citations)
    
    duration = time.time() - start_time
    logger.log_agent_end("writer", {"report": report_with_citations[:100]}, duration)
    
    return {**state, "report": report_with_citations}


def judge(state: AgentState):
    from .config import get_config
    import time

    logger = get_logger()
    config = get_config()
    cache = get_cache()
    cost_estimator = get_cost_estimator()
    
    logger.log_agent_start("judge", {"query": state["query"]})
    start_time = time.time()
    
    # Check cache first
    judge_cache_key = f"{state['query']}_{state.get('report', '')[:100]}"
    cached_score = cache.get("judge", judge_cache_key)
    if cached_score:
        logger.log_cache_hit("judge", judge_cache_key)
        duration = time.time() - start_time
        logger.log_agent_end("judge", {"score": cached_score}, duration)
        return {**state, "score": cached_score}
    
    logger.log_cache_miss("judge", judge_cache_key)
    
    llm = get_llm(config.judge_model, 0.0)
    prompt = [
        SystemMessage(content="Score this report 0-10 on accuracy, citations, completeness. Output ONLY a number."),
        HumanMessage(content=state["report"]),
    ]
    
    try:
        score_response = llm.invoke(prompt).content.strip()
        score = float(score_response)
    except Exception as e:
        logger.log_error("judge", e, {"fallback_score": 5.0})
        score = 5.0
    
    # Estimate costs
    tokens_in = cost_estimator.estimate_tokens(state['report'])
    tokens_out = cost_estimator.estimate_tokens(str(score))
    cost = cost_estimator.estimate_call_cost(
        config.judge_model,
        tokens_in,
        tokens_out
    )
    logger.log_api_call(config.judge_model, tokens_in, tokens_out, cost)
    
    # Cache the result
    cache.set("judge", judge_cache_key, score)
    
    duration = time.time() - start_time
    logger.log_agent_end("judge", {"score": score}, duration)
    
    return {**state, "score": score}


def build_graph():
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

    return builder.compile()


graph = build_graph()
