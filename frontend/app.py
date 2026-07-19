import streamlit as st
import requests
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get backend URL from environment or use default
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

# Page configuration
st.set_page_config(
    page_title="Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with Teal to Blue gradient color palette
st.markdown("""
<style>
    /* Color palette - Teal to Blue gradient */
    :root {
        --color-light-teal: #A7D8D8;
        --color-teal: #5BBAD5;
        --color-dark-teal: #3B9FB5;
        --color-medium-blue: #2F6F8F;
        --color-dark-blue: #1B3F5C;
        
        --primary-color: #3B9FB5;
        --secondary-color: #2F6F8F;
        --accent-color: #5BBAD5;
        --danger-color: #EF4444;
        --light-bg: #F0F7F7;
        --card-bg: #FFFFFF;
        --text-primary: #1B3F5C;
        --text-secondary: #4A6B7C;
        --border-color: #D4E8E8;
    }
    
    /* Overall page styling */
    .main {
        background-color: var(--light-bg);
    }
    
    /* Header styling */
    .header-container {
        background: linear-gradient(135deg, #A7D8D8 0%, #5BBAD5 50%, #2F6F8F 100%);
        color: white;
        padding: 2.5rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        box-shadow: 0 8px 24px rgba(47, 111, 143, 0.15);
    }
    
    .header-container h1 {
        margin: 0;
        font-size: 2.8rem;
        font-weight: 700;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    .header-container p {
        margin: 0.75rem 0 0 0;
        font-size: 1.15rem;
        opacity: 0.98;
        font-weight: 500;
    }
    
    /* Card styling */
    .card {
        background: white;
        border: 2px solid var(--border-color);
        border-radius: 16px;
        padding: 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 12px rgba(47, 111, 143, 0.08);
        transition: all 0.3s ease;
    }
    
    .card:hover {
        border-color: var(--accent-color);
        box-shadow: 0 8px 24px rgba(47, 111, 143, 0.12);
        transform: translateY(-2px);
    }
    
    .card-title {
        font-size: 1.4rem;
        font-weight: 700;
        color: var(--primary-color);
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* Input styling */
    .stTextArea textarea {
        border: 2px solid var(--border-color) !important;
        border-radius: 10px !important;
        font-size: 1rem !important;
        padding: 1rem !important;
        background-color: #F8FCFC !important;
    }
    
    .stTextArea textarea:focus {
        border: 2px solid var(--accent-color) !important;
        box-shadow: 0 0 0 4px rgba(91, 186, 213, 0.1) !important;
        background-color: white !important;
    }
    
    /* Radio button styling */
    .stRadio > label {
        display: flex;
        align-items: center;
        padding: 0.7rem;
        cursor: pointer;
        border-radius: 8px;
        transition: all 0.2s ease;
    }
    
    .stRadio > label:hover {
        background-color: rgba(91, 186, 213, 0.05);
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #5BBAD5 0%, #3B9FB5 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.9rem 1.8rem;
        font-weight: 700;
        font-size: 1rem;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(91, 186, 213, 0.3);
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 20px rgba(91, 186, 213, 0.4);
        background: linear-gradient(135deg, #3B9FB5 0%, #2F6F8F 100%);
    }
    
    .stButton > button:active {
        transform: translateY(-1px);
    }
    
    /* Success message */
    .stSuccess {
        background: linear-gradient(135deg, rgba(167, 216, 216, 0.2), rgba(91, 186, 213, 0.2)) !important;
        color: #1B3F5C !important;
        border: 2px solid var(--accent-color) !important;
        border-radius: 10px !important;
        padding: 1.2rem !important;
        font-weight: 600;
    }
    
    /* Error message */
    .stError {
        background-color: #FEE2E2 !important;
        color: #7F1D1D !important;
        border: 2px solid #FECACA !important;
        border-radius: 10px !important;
        padding: 1.2rem !important;
        font-weight: 600;
    }
    
    /* Report text area */
    .report-container {
        background: linear-gradient(135deg, #F8FCFC 0%, #F0F7F7 100%);
        border: 2px solid var(--border-color);
        border-radius: 12px;
        padding: 2rem;
        line-height: 1.8;
        color: var(--text-primary);
    }
    
    /* Depth badge */
    .depth-badge {
        display: inline-block;
        padding: 0.6rem 1.2rem;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.9rem;
        margin-right: 0.5rem;
    }
    
    .depth-low {
        background: linear-gradient(135deg, #A7D8D8 0%, #87C4CB 100%);
        color: white;
    }
    
    .depth-medium {
        background: linear-gradient(135deg, #5BBAD5 0%, #3FA3C3 100%);
        color: white;
    }
    
    .depth-high {
        background: linear-gradient(135deg, #2F6F8F 0%, #1B527A 100%);
        color: white;
    }
    
    /* Score display */
    .score-container {
        display: flex;
        align-items: center;
        gap: 1.5rem;
        padding: 1.8rem;
        background: linear-gradient(135deg, #A7D8D8 0%, #5BBAD5 50%, #2F6F8F 100%);
        border-radius: 12px;
        border-left: 6px solid #2F6F8F;
        color: white;
        box-shadow: 0 6px 20px rgba(47, 111, 143, 0.2);
    }
    
    .score-value {
        font-size: 2.5rem;
        font-weight: 800;
        color: white;
    }
    
    /* Download section */
    .download-section {
        background: linear-gradient(135deg, rgba(167, 216, 216, 0.15) 0%, rgba(91, 186, 213, 0.15) 100%);
        border: 2px dashed var(--accent-color);
        border-radius: 12px;
        padding: 2rem;
        text-align: center;
    }
    
    /* Selectbox styling */
    .stSelectbox > div > div {
        border: 2px solid var(--border-color) !important;
        border-radius: 10px !important;
        background-color: #F8FCFC !important;
    }
    
    .stSelectbox > div > div:focus-within {
        border: 2px solid var(--accent-color) !important;
        background-color: white !important;
    }
    
    /* File uploader styling */
    .stFileUploader {
        border: 2px dashed var(--border-color) !important;
        border-radius: 10px !important;
    }
    
    /* Divider */
    .stDivider {
        border-color: var(--border-color) !important;
    }
    
    /* Section label */
    .section-label {
        font-weight: 700;
        color: var(--primary-color);
        font-size: 1.1rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "report_data" not in st.session_state:
    st.session_state.report_data = None

# Header
st.markdown("""
<div class="header-container">
    <h1>🔬 Research Agent</h1>
    <p>Powerful AI-driven research with depth control and multiple export formats</p>
</div>
""", unsafe_allow_html=True)

# Main content
with st.form("research_query_form", clear_on_submit=False):
    st.markdown('<div class="card-title">📝 Research Configuration</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        query = st.text_area(
            "Research Query",
            height=120,
            placeholder="Enter your research question here...",
            help="Be specific and detailed for better results"
        )
    
    with col2:
        st.markdown('<div class="section-label">🎯 Research Depth</div>', unsafe_allow_html=True)
        depth = st.radio(
            "Select depth level:",
            options=["low", "medium", "high"],
            index=1,
            key="depth_selection_radio",
            help="• Low: Quick overview (faster)\n• Medium: Balanced (recommended)\n• High: Comprehensive (slower)"
        )
    
    st.markdown("---")
    
    st.markdown('<div class="section-label">📄 Upload Documents</div>', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        "Choose files to enhance your research",
        accept_multiple_files=True,
        key="document_file_uploader",
        help="Supports PDF, TXT, DOCX and other text formats"
    )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        submitted = st.form_submit_button("🚀 Run Research", use_container_width=True)

# Processing
if submitted:
    if not query.strip():
        st.error("❌ Please enter a research query.")
    else:
        # Create progress container
        progress_container = st.container()
        
        with progress_container:
            st.markdown("""
            <style>
                .progress-step {
                    padding: 10px;
                    margin: 5px 0;
                    border-radius: 8px;
                    background-color: #f0f4f8;
                    border-left: 4px solid #5BBAD5;
                    font-size: 0.95rem;
                }
                .progress-step.active {
                    background-color: #e3f2fd;
                    border-left-color: #2F6F8F;
                    font-weight: 500;
                }
                .progress-step.completed {
                    background-color: #e8f5e9;
                    border-left-color: #4caf50;
                }
            </style>
            """, unsafe_allow_html=True)
            
            # Show initial progress
            st.markdown("<div class='progress-step active'>🔍 Validating query...</div>", unsafe_allow_html=True)
            st.markdown("<div class='progress-step'>📋 Creating research plan...</div>", unsafe_allow_html=True)
            st.markdown("<div class='progress-step'>🌐 Searching the web...</div>", unsafe_allow_html=True)
            st.markdown("<div class='progress-step'>📚 Analyzing documents...</div>", unsafe_allow_html=True)
            st.markdown("<div class='progress-step'>✍️ Writing report...</div>", unsafe_allow_html=True)
            st.markdown("<div class='progress-step'>🎯 Final scoring...</div>", unsafe_allow_html=True)
        
        # Processing section
        files = []
        for uploaded in uploaded_files or []:
            files.append((uploaded.name, uploaded.getvalue()))

        form_data = {"query": query, "depth": depth}
        multipart_files = []
        for name, payload in files:
            multipart_files.append(("documents", (name, payload, "application/octet-stream")))

        try:
            with st.spinner("🚀 Running research pipeline..."):
                response = requests.post(
                    f"{BACKEND_URL}/research",
                    data=form_data,
                    files=multipart_files,
                    timeout=300,
                )
            
            response.raise_for_status()
            payload = response.json()
            
            # Clear progress container and show results
            progress_container.empty()
            
            # Store report data in session
            st.session_state.report_data = {
                "query": query,
                "report": payload.get("report", ""),
                "score": payload.get("score", 0.0),
                "depth": payload.get("depth", depth),
                "from_cache": payload.get("from_cache", False),
                "quality_score": payload.get("quality_score", 0.0),
                "cost_estimate": payload.get("cost_estimate", "N/A"),
                "cache_stats": payload.get("cache_stats", {}),
            }
            
            # Success message with cache indicator
            cache_indicator = "📚 (Cached)" if payload.get("from_cache") else "✨ (Fresh)"
            st.markdown(f"""
            <div class="score-container">
                <div style="font-size: 1.2rem; font-weight: 700;">✅ Research Complete! {cache_indicator}</div>
                <div class="score-value">{payload.get("score", 0):.1f}/10</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Show cache and cost stats in columns
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("""
                <div class="card" style="text-align: center;">
                    <div style="color: #3B9FB5; font-size: 1.2rem; font-weight: 700;">⚡ Quality</div>
                    <div style="color: #2F6F8F; font-size: 1.5rem; font-weight: 800;">
                        {:.1f}/10
                    </div>
                </div>
                """.format(payload.get("quality_score", 0)), unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="card" style="text-align: center;">
                    <div style="color: #3B9FB5; font-size: 1.2rem; font-weight: 700;">💰 Cost</div>
                    <div style="color: #2F6F8F; font-size: 1.5rem; font-weight: 800;">
                        {payload.get("cost_estimate", "N/A")}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                cache_stats = payload.get("cache_stats", {})
                total_cached = cache_stats.get("total", 0)
                st.markdown(f"""
                <div class="card" style="text-align: center;">
                    <div style="color: #3B9FB5; font-size: 1.2rem; font-weight: 700;">💾 Cached</div>
                    <div style="color: #2F6F8F; font-size: 1.5rem; font-weight: 800;">
                        {total_cached}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Report section
            st.markdown('<div class="card-title">📋 Research Report</div>', unsafe_allow_html=True)
            st.markdown('<div class="report-container">', unsafe_allow_html=True)
            st.markdown(payload.get("report", ""), unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Citations section
            citations = payload.get("citations", [])
            if citations:
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("""
                <style>
                    .citation-card {
                        background-color: #f8f9fa;
                        border-left: 4px solid #5BBAD5;
                        padding: 12px;
                        margin: 8px 0;
                        border-radius: 4px;
                    }
                    .citation-id {
                        color: #2F6F8F;
                        font-weight: 700;
                        font-size: 0.9rem;
                    }
                    .citation-source {
                        color: #1B3F5C;
                        font-weight: 600;
                        word-break: break-word;
                    }
                    .citation-url {
                        color: #5BBAD5;
                        font-size: 0.85rem;
                        word-break: break-all;
                    }
                    .citation-snippet {
                        color: #555;
                        font-size: 0.85rem;
                        font-style: italic;
                        margin-top: 6px;
                        padding-top: 6px;
                        border-top: 1px solid #e0e0e0;
                    }
                </style>
                """, unsafe_allow_html=True)
                
                st.markdown('<div class="card-title">📚 Sources & References</div>', unsafe_allow_html=True)
                
                # Separate web and document citations
                web_citations = [c for c in citations if c.get('type') == 'web']
                doc_citations = [c for c in citations if c.get('type') == 'document']
                
                # Display web citations
                if web_citations:
                    st.markdown("**🌐 Web Sources:**")
                    for citation in web_citations:
                        source = citation.get('source', 'Unknown Source')
                        url = citation.get('url', '')
                        snippet = citation.get('snippet', '')
                        cid = citation.get('id', 'unknown').upper()
                        
                        # Clean source text
                        if "<" in source or "object at 0x" in source:
                            source = "Web Article"
                        
                        citation_html = f'<div class="citation-card">'
                        citation_html += f'<span class="citation-id">[{cid}]</span> '
                        
                        if url:
                            citation_html += f'<span class="citation-source"><a href="{url}" target="_blank">{source}</a></span>'
                        else:
                            citation_html += f'<span class="citation-source">{source}</span>'
                        
                        if url:
                            citation_html += f'<br><span class="citation-url">{url}</span>'
                        
                        if snippet:
                            citation_html += f'<div class="citation-snippet">"{snippet}..."</div>'
                        
                        citation_html += '</div>'
                        st.markdown(citation_html, unsafe_allow_html=True)
                
                # Display document citations
                if doc_citations:
                    if web_citations:
                        st.markdown("")
                    st.markdown("**📄 Document Sources:**")
                    for citation in doc_citations:
                        source = citation.get('source', 'Uploaded Document')
                        snippet = citation.get('snippet', '')
                        cid = citation.get('id', 'unknown').upper()
                        
                        citation_html = f'<div class="citation-card">'
                        citation_html += f'<span class="citation-id">[{cid}]</span> '
                        citation_html += f'<span class="citation-source">{source}</span>'
                        
                        if snippet:
                            citation_html += f'<div class="citation-snippet">"{snippet}..."</div>'
                        
                        citation_html += '</div>'
                        st.markdown(citation_html, unsafe_allow_html=True)
        
        
        except requests.exceptions.Timeout:
            st.error("⏱️ Request timed out. Please try again with a lower depth level.")
        except requests.exceptions.ConnectionError:
            st.error(f"Cannot connect to backend. Make sure the server is running on {BACKEND_URL}")
        except requests.exceptions.HTTPError as e:
            # Check if it's a validation error (400 status)
            try:
                error_data = e.response.json()
                error_msg = error_data.get("detail", str(e))
                
                # Special handling for blocked queries
                if "not allowed" in error_msg.lower() or "prohibited" in error_msg.lower():
                    st.error(f"""
                    🚫 **Query Blocked**
                    
                    {error_msg}
                    
                    Please try a different query with legitimate research intent.
                    """)
                else:
                    st.error(f"❌ Validation Error: {error_msg}")
            except:
                st.error(f"❌ Error: {str(e)}")
        except Exception as exc:
            st.error(f"❌ Error: {str(exc)}")

# Show download options if report exists
if st.session_state.report_data:
    st.markdown("<br>", unsafe_allow_html=True)
    st.divider()
    st.markdown("<br>", unsafe_allow_html=True)
    
    st.markdown("""
    <div class="card">
        <div class="card-title">📥 Download & Export</div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        export_format = st.selectbox(
            "Export Format",
            options=["json", "csv", "markdown", "txt", "html"],
            key="export_format_selectbox",
            format_func=lambda x: {
                "json": "📊 JSON",
                "csv": "📈 CSV",
                "markdown": "📝 Markdown",
                "txt": "📄 Text",
                "html": "🌐 HTML"
            }[x]
        )
    
    with col2:
        depth_badge = {
            "low": '<span class="depth-badge depth-low">⚡ Low</span>',
            "medium": '<span class="depth-badge depth-medium">⚙️ Medium</span>',
            "high": '<span class="depth-badge depth-high">🔥 High</span>'
        }
        st.markdown(f"**Depth:** {depth_badge[st.session_state.report_data['depth']]}", unsafe_allow_html=True)
    
    with col3:
        if st.button("📥 Download Report", use_container_width=True, key="download_report_btn"):
            try:
                export_data = {
                    "query": st.session_state.report_data["query"],
                    "report": st.session_state.report_data["report"],
                    "score": st.session_state.report_data["score"],
                    "depth": st.session_state.report_data["depth"],
                    "format": export_format,
                }
                
                response = requests.post(
                    f"{BACKEND_URL}/export",
                    data=export_data,
                )
                response.raise_for_status()
                
                # Determine file extension
                ext_map = {
                    "json": "json",
                    "csv": "csv",
                    "markdown": "md",
                    "txt": "txt",
                    "html": "html",
                }
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"research_{timestamp}.{ext_map[export_format]}"
                
                st.download_button(
                    label=f"⬇️ {export_format.upper()} ({filename})",
                    data=response.content,
                    file_name=filename,
                    mime=response.headers.get("content-type", "application/octet-stream"),
                    key="download_button_export"
                )
            except Exception as exc:
                st.error(f"❌ Export failed: {exc}")
    
    st.markdown("</div>", unsafe_allow_html=True)

# Footer
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
---
<div style="text-align: center; color: #4A6B7C; font-size: 0.9rem; font-weight: 500;">
    <p>🚀 Powered by LangGraph | 🤖 AI Research Agent | © 2024</p>
</div>
""", unsafe_allow_html=True)

# Sidebar - Cache Management & Stats
with st.sidebar:
    st.markdown("---")
    st.markdown("### ⚙️ Settings & Stats")
    
    # Try to fetch stats from backend
    try:
        stats_response = requests.get(f"{BACKEND_URL}/stats", timeout=5)
        stats = stats_response.json() if stats_response.ok else {}
    except:
        stats = {}
    
    # Cache statistics
    if "cache" in stats:
        cache_stats = stats["cache"]
        st.markdown("**📚 Cache Status**")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Memory", cache_stats.get("memory_entries", 0))
        with col2:
            st.metric("Disk", cache_stats.get("disk_entries", 0))
    
    # Cost statistics
    if "cost" in stats:
        cost_info = stats["cost"]
        st.markdown("**💰 Cost Tracking**")
        st.metric("Estimated Cost", cost_info.get("total_estimated", "$0.00"))
    
    # Guardrails statistics
    if "guardrails" in stats:
        gr_stats = stats["guardrails"]
        st.markdown("**🛡️ Query Stats**")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Queries", gr_stats.get("total_queries", 0))
        with col2:
            st.metric("Blocked", gr_stats.get("blocked_queries", 0))
    
    st.markdown("---")
    st.markdown("**🗑️ Cache Management**")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Clear All", use_container_width=True):
            try:
                requests.post(f"{BACKEND_URL}/cache/clear", timeout=5)
                st.success("Cache cleared!")
                st.rerun()
            except:
                st.error("Failed to clear cache")
    
    with col2:
        if st.button("Clear Expired", use_container_width=True):
            try:
                result = requests.post(f"{BACKEND_URL}/cache/clear-expired", timeout=5).json()
                st.success(f"Deleted {result.get('deleted', 0)} entries")
                st.rerun()
            except:
                st.error("Failed to clear expired")
    
    st.markdown("---")
    st.markdown("**ℹ️ How Caching Helps**")
    st.info("""
    🚀 **Faster Results**: Repeated queries use cached results instantly
    💰 **Reduce Costs**: No redundant API calls to LLM providers
    📈 **Better Performance**: Minimizes token usage
    """)

