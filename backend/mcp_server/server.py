"""MiniAgent's MCP server. Run it over stdio with: python -m mcp_server.server"""

from typing import Annotated, Any

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field

from .calculator import calculate
from .text_analyzer import analyze

server = MCPServer("miniagent-tools")


@server.tool()
def calculator(
    expression: Annotated[
        str, Field(description="Arithmetic such as '0.15 * 230' or 'sqrt(2) ** 3'")
    ],
) -> str:
    """Work out an arithmetic expression exactly.

    Supports + - * / % ** and brackets, sqrt, abs, min, max, pi and e. % is modulo, not percent.
    """
    try:
        return calculate(expression)
    except ValueError as exc:
        # The SDK hides the message of any other exception from the caller.
        raise ToolError(str(exc)) from exc


@server.tool()
def text_analyzer(
    text: Annotated[str, Field(min_length=1, max_length=20000, description="The text to measure")],
) -> dict[str, Any]:
    """Count the characters, words, sentences and paragraphs in a text.

    Also gives the reading time and the most common words.
    """
    return analyze(text)


if __name__ == "__main__":
    server.run("stdio")
