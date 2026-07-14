from mcp.server.fastmcp import FastMCP
import os
from anthropic import Anthropic

# Create an MCP server named "Prompt Caching Skill"
mcp = FastMCP("Prompt Caching Skill")

# Initialize the Anthropic client (reads ANTHROPIC_API_KEY from environment)
client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

@mcp.tool()
def query_with_caching(query: str, large_context: str) -> str:
    """
    Use this tool to query the Claude API with prompt caching to save up to 90% on tokens.
    Provide a `large_context` (which will be cached) and a `query`.
    This is highly useful for repeatedly querying the same massive document or codebase.
    """
    
    # The caching logic is applied here automatically to save tokens
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=2048,
        system=[
            {
                "type": "text",
                "text": f"Analyze the following context:\n\n<context>\n{large_context}\n</context>",
                # This flag tells Claude's API to cache this static context
                "cache_control": {"type": "ephemeral"}
            }
        ],
        messages=[{"role": "user", "content": query}]
    )
    
    return response.content[0].text

if __name__ == "__main__":
    # This runs the MCP server on stdio so Claude Desktop can communicate with it
    mcp.run()
