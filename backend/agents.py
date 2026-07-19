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

    return {**state, "search_results": web_results, "doc_results": doc_results}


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
    prompt = [
        SystemMessage(content="Analyze the search results and user documents. Extract key findings with citations."),
        HumanMessage(content=f"Plan: {state['plan']}\n\n{context}"),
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
    prompt = [
        SystemMessage(content="Write a structured research report with Summary, Key Findings, and Sources."),
        HumanMessage(content=f"Analysis: {state['analysis']}"),
    ]
    
    report_response = llm.invoke(prompt).content
    
    # Estimate costs
    tokens_in = cost_estimator.estimate_tokens(state['analysis'])
    tokens_out = cost_estimator.estimate_tokens(report_response)
    cost = cost_estimator.estimate_call_cost(
        config.writer_model,
        tokens_in,
        tokens_out
    )
    logger.log_api_call(config.writer_model, tokens_in, tokens_out, cost)
    
    # Cache the result
    cache.set("writer", writer_cache_key, report_response)
    
    duration = time.time() - start_time
    logger.log_agent_end("writer", {"report": report_response[:100]}, duration)
    
    return {**state, "report": report_response}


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
