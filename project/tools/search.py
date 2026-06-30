"""
tools/search.py
----------------
Placeholder for any external search / retrieval tool (web search, vector
DB lookup, SQL query, REST API call, etc.).

Agents can import `run_search` and call it without caring about the
underlying implementation. Swap the internals to whatever API your
hackathon problem requires (e.g., Tavily, SerpAPI, a domain database).
"""

from typing import List, Dict, Any
from config import get_logger

logger = get_logger(__name__)


def run_search(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Generic search function placeholder.

    Replace the body of this function with a real integration, e.g.:
        - Tavily / SerpAPI web search
        - A vector store similarity search (FAISS, Chroma, Pinecone)
        - A REST API call to a domain-specific data source

    Args:
        query: The search query string.
        top_k: Number of results to return.

    Returns:
        A list of result dicts, each with at least a "title" and "content".
    """
    logger.info("run_search called with query=%r top_k=%d", query, top_k)

    # ----------------------------------------------------------------
    # TODO (hackathon): Replace this stub with a real search integration.
    # Example with Tavily:
    #
    #   from tavily import TavilyClient
    #   client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    #   results = client.search(query=query, max_results=top_k)
    #   return results["results"]
    # ----------------------------------------------------------------
    return [
        {
            "title": f"Placeholder result {i+1} for '{query}'",
            "content": "Replace tools/search.py with a real search integration.",
        }
        for i in range(top_k)
    ]
