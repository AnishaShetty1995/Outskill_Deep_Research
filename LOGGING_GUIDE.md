# 📊 Agent Logging System Guide

## Overview

The Research Agent includes a comprehensive logging system that tracks all agent execution, including:
- ✅ Agent start/end events with execution times
- 💾 Cache hits and misses
- 🔌 API calls with token and cost estimates
- 🔎 Search operations with result counts
- 🛡️ Query validation and guardrails
- ❌ Error tracking with context
- 📈 Performance metrics and summaries

## Quick Start

### 1. View Logs in Real-Time

Run a research query and watch the console for detailed logs:

```
▶️  [planner] Starting execution
📚 [CACHE] Miss: planner
🔌 [API] openai/gpt-4o-mini | In: 45 tokens | Out: 120 tokens | Cost: $0.000015
✅ [planner] Completed in 1.23s

▶️  [researcher] Starting execution
🔎 [web_search] Found 5 results for: climate change...
📚 [CACHE] Hit: doc_search
✅ [researcher] Completed in 2.15s
```

### 2. Get Logs via API

#### Get all logs:
```bash
curl http://localhost:8000/logs
```

#### Filter by component:
```bash
curl "http://localhost:8000/logs?component=planner"
```

#### Filter by type:
```bash
curl "http://localhost:8000/logs?log_type=api_call"
curl "http://localhost:8000/logs?log_type=cache_hit"
```

### 3. Get Execution Summary

```bash
curl http://localhost:8000/logs/summary
```

Response:
```json
{
  "execution_summary": {
    "total_execution_time": 8.53,
    "agent_times": {
      "planner": 1.23,
      "researcher": 2.15,
      "analyst": 2.34,
      "writer": 1.87,
      "judge": 0.94
    },
    "total_logs": 47,
    "log_types": {
      "cache_hits": 3,
      "cache_misses": 2,
      "api_calls": 5,
      "errors": 0,
      "searches": 7
    }
  }
}
```

### 4. Export Logs to File

```bash
curl -X POST http://localhost:8000/logs/export > agent_logs.json
```

## Log Types

### Cache Operations
- **cache_hit**: Cache successfully returned cached value
  ```
  📚 [CACHE] Hit: planner
  ```
- **cache_miss**: Cache miss, new computation required
  ```
  🔄 [CACHE] Miss: planner
  ```

### API Calls
- **api_call**: LLM API call with token/cost info
  ```
  🔌 [API] openai/gpt-4o | In: 1200 tokens | Out: 450 tokens | Cost: $0.025
  ```

### Search Operations
- **search**: Web or document search results
  ```
  🔎 [web_search] Found 5 results for: climate change...
  🔎 [doc_search] Found 3 results for: climate change...
  ```

### Validation
- **validation**: Query or response validation results
  ```
  ✅ [VALIDATION] query_validation: Query accepted
  ✅ [VALIDATION] response_quality: Quality score: 0.92
  ```

### Errors
- **error**: Exceptions with context
  ```
  ❌ [analyst] Error: Connection timeout
  ```

### Guardrails
- **query_blocked**: Query rejected by guardrails
  ```
  🛑 [GUARDRAILS] Query blocked: Rate limit exceeded
  ```

## Agent Execution Flow

Each research request logs the complete execution flow:

```
START: /research endpoint
  ├─ [planner] Receives query → generates search plan
  ├─ [researcher] Performs web search + doc search
  ├─ [analyst] Analyzes results
  ├─ [writer] Generates report
  ├─ [judge] Scores report
END: Returns complete report with metrics
```

## Performance Metrics

The logging system tracks:
- **Execution Time**: How long each agent takes
- **Cache Performance**: Hit rate and effectiveness
- **Token Usage**: Estimated tokens per API call
- **Cost Estimation**: Approximate cost per model
- **Quality Metrics**: Response quality scores

## Example Log Output

```
2024-01-15 14:30:45 - research-agent - INFO - ▶️  [research_request] Starting execution
2024-01-15 14:30:45 - research-agent - INFO - ✅ [VALIDATION] query_validation: Query accepted: what is climate change?...
2024-01-15 14:30:45 - research-agent - INFO - 🔄 [CACHE] Miss: research_complete
2024-01-15 14:30:45 - research-agent - INFO - ▶️  [planner] Starting execution
2024-01-15 14:30:46 - research-agent - INFO - 🔄 [CACHE] Miss: planner
2024-01-15 14:30:46 - research-agent - INFO - 🔌 [API] openai/gpt-4o-mini | In: 45 tokens | Out: 120 tokens | Cost: $0.000015
2024-01-15 14:30:47 - research-agent - INFO - ✅ [planner] Completed in 1.23s
2024-01-15 14:30:47 - research-agent - INFO - ▶️  [researcher] Starting execution
2024-01-15 14:30:47 - research-agent - INFO - 🔄 [CACHE] Miss: web_search
2024-01-15 14:30:48 - research-agent - INFO - 🔎 [web_search] Found 5 results for: what is climate change?...
2024-01-15 14:30:48 - research-agent - INFO - ✅ [researcher] Completed in 2.15s
```

## Log Files

Logs are also written to:
- `.logs/agent_debug.log` - Complete debug log file

## API Endpoints for Logging

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/logs` | GET | Get all logs with optional filtering |
| `/logs?component=planner` | GET | Get logs for specific component |
| `/logs?log_type=api_call` | GET | Get logs by type |
| `/logs/summary` | GET | Get execution summary |
| `/logs/export` | POST | Export logs to JSON file |
| `/logs/clear` | POST | Clear all logs |

## Using Logs for Debugging

### Find Cache Issues
```bash
curl "http://localhost:8000/logs?log_type=cache_miss" | jq '.logs'
```

### Find Slow Agents
Look at `agent_times` in summary to identify bottlenecks

### Find Errors
```bash
curl "http://localhost:8000/logs?log_type=error" | jq '.logs'
```

### Estimate Costs
Check API calls in logs and sum up costs

## Log Analysis Tips

1. **Cache Effectiveness**: Compare cache_hits vs cache_misses
2. **Performance**: Look at agent execution times to find bottlenecks
3. **Quality**: Check response_quality validation scores
4. **Costs**: Monitor API call logs for spending patterns
5. **Errors**: Track errors for debugging and optimization

## Disable Logging (if needed)

Logging is always enabled, but you can change the level in `logging_system.py`:

```python
logger = get_logger(log_level="WARNING")  # Only show warnings/errors
```

## Integration with Frontend

The logs are available in the sidebar of the Streamlit frontend showing:
- Total queries processed
- Blocked queries
- Cost estimates
- Cache statistics

## Troubleshooting

### Logs not appearing
- Ensure `.logs/` directory exists (created automatically)
- Check terminal for console output
- Verify logging is imported in agents.py

### Performance impact
- Logging has minimal overhead (~1-2% execution time)
- Disable file logging if needed by commenting out file handler

### File size
- Log files grow over time; export and clear periodically
- Use `/logs/clear` endpoint to reset logs

## Future Enhancements

Potential logging improvements:
- Real-time log streaming via WebSocket
- Log visualization dashboard
- Automatic log rotation and archival
- Machine learning for anomaly detection
- Log-based performance recommendations
