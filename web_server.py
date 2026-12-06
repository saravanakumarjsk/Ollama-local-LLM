from datetime import datetime
from ddgs import DDGS
from mcp.server import MCPServer

# Initialize the MCP v2 server
mcp = MCPServer("LocalWebTools")


@mcp.tool()
def get_current_datetime() -> str:
    """Return the exact current local date, day of the week, and time.
    Always call this first when the user asks for today's date or recent news."""
    return datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")


@mcp.tool()
def web_search(query: str, max_results: int = 5) -> str:
    """Search the web across multiple search engines for facts and general information."""
    try:
        results = DDGS().text(query, max_results=max_results)
    except Exception as exc:
        return f"Search error: {exc}"

    if not results:
        return "No search results found."

    return "\n\n---\n\n".join(
        f"Title: {r.get('title')}\nURL: {r.get('href')}\nSnippet: {r.get('body')}"
        for r in results
    )


@mcp.tool()
def news_search(query: str, max_results: int = 5) -> str:
    """Search recent news headlines and articles for a topic."""
    try:
        results = DDGS().news(query, max_results=max_results)
    except Exception as exc:
        return f"News search error: {exc}"

    if not results:
        return "No news results found."

    return "\n\n---\n\n".join(
        f"Date: {r.get('date')}\nSource: {r.get('source')}\n"
        f"Title: {r.get('title')}\nURL: {r.get('url')}\nSnippet: {r.get('body')}"
        for r in results
    )


if __name__ == "__main__":
    # Runs over stdio transport by default
    mcp.run()