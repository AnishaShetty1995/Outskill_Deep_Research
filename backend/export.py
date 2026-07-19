import json
import csv
from datetime import datetime
from io import BytesIO, StringIO


def export_json(report: str, score: float, query: str, depth: str) -> bytes:
    """Export research results as JSON."""
    data = {
        "timestamp": datetime.now().isoformat(),
        "query": query,
        "depth": depth,
        "score": score,
        "report": report,
    }
    return json.dumps(data, indent=2).encode("utf-8")


def export_csv(report: str, score: float, query: str, depth: str) -> bytes:
    """Export research results as CSV."""
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["Timestamp", datetime.now().isoformat()])
    writer.writerow(["Query", query])
    writer.writerow(["Depth", depth])
    writer.writerow(["Score", score])
    writer.writerow(["Report", report])
    return output.getvalue().encode("utf-8")


def export_markdown(report: str, score: float, query: str, depth: str) -> bytes:
    """Export research results as Markdown."""
    markdown = f"""# Research Report

**Query:** {query}  
**Depth:** {depth}  
**Score:** {score}/10  
**Generated:** {datetime.now().isoformat()}

---

## Report

{report}
"""
    return markdown.encode("utf-8")


def export_txt(report: str, score: float, query: str, depth: str) -> bytes:
    """Export research results as plain text."""
    text = f"""{'='*60}
RESEARCH REPORT
{'='*60}

Query: {query}
Depth: {depth}
Score: {score}/10
Generated: {datetime.now().isoformat()}

{'-'*60}

{report}

{'='*60}
"""
    return text.encode("utf-8")


def export_html(report: str, score: float, query: str, depth: str) -> bytes:
    """Export research results as HTML."""
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Research Report</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .header {{
            background-color: #2c3e50;
            color: white;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 20px;
        }}
        .metadata {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 10px;
            margin: 15px 0;
        }}
        .metadata-item {{
            background: #ecf0f1;
            padding: 10px;
            border-radius: 3px;
        }}
        .metadata-label {{
            font-weight: bold;
            color: #2c3e50;
        }}
        .score {{
            font-size: 24px;
            color: #27ae60;
            font-weight: bold;
        }}
        .report {{
            background: white;
            padding: 20px;
            border-radius: 5px;
            line-height: 1.6;
        }}
        .report p {{
            margin: 10px 0;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Research Report</h1>
    </div>
    
    <div class="metadata">
        <div class="metadata-item">
            <div class="metadata-label">Query:</div>
            <div>{query}</div>
        </div>
        <div class="metadata-item">
            <div class="metadata-label">Depth:</div>
            <div>{depth}</div>
        </div>
        <div class="metadata-item">
            <div class="metadata-label">Score:</div>
            <div class="score">{score}/10</div>
        </div>
        <div class="metadata-item">
            <div class="metadata-label">Generated:</div>
            <div>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
        </div>
    </div>
    
    <div class="report">
        {report.replace(chr(10), '<br>')}
    </div>
</body>
</html>"""
    return html.encode("utf-8")


def get_export_content(report: str, score: float, query: str, depth: str, format_type: str) -> tuple:
    """
    Get exported content and filename based on format type.
    Returns: (content_bytes, filename, media_type)
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    exporters = {
        "json": (export_json, f"research_{timestamp}.json", "application/json"),
        "csv": (export_csv, f"research_{timestamp}.csv", "text/csv"),
        "markdown": (export_markdown, f"research_{timestamp}.md", "text/markdown"),
        "txt": (export_txt, f"research_{timestamp}.txt", "text/plain"),
        "html": (export_html, f"research_{timestamp}.html", "text/html"),
    }
    
    if format_type not in exporters:
        format_type = "json"
    
    exporter, filename, media_type = exporters[format_type]
    content = exporter(report, score, query, depth)
    
    return content, filename, media_type
