"""These tests start the real MCP server as a separate process."""

import asyncio
import json
import sys

import pytest
from mcp import StdioServerParameters

from app.mcp_client import McpService


@pytest.fixture
async def mcp():
    service = McpService(retry_seconds=0.1)
    await service.start()
    yield service
    await service.stop()


async def test_lists_tools_with_schemas(mcp):
    tools = {tool.name: tool for tool in mcp.tools}
    assert set(tools) == {"calculator", "text_analyzer"}
    assert tools["calculator"].input_schema["required"] == ["expression"]
    assert tools["calculator"].description


async def test_calls_both_tools(mcp):
    answer = await mcp.call_tool("calculator", {"expression": "0.15 * 230"})
    assert (answer.text, answer.is_error) == ("34.5", False)
    stats = await mcp.call_tool("text_analyzer", {"text": "one two"})
    assert json.loads(stats.text)["words"] == 2


async def test_tool_errors_are_reported_and_keep_the_connection(mcp):
    bad = await mcp.call_tool("calculator", {"expression": "1 / 0"})
    assert bad.is_error and "divide by zero" in bad.text
    assert (await mcp.call_tool("calculator", {})).is_error
    assert (await mcp.call_tool("no_such_tool", {})).is_error
    assert (await mcp.call_tool("calculator", {"expression": "1 + 1"})).text == "2"


async def test_reconnects_after_the_connection_breaks(mcp):
    mcp._broken.set()
    async with asyncio.timeout(15):
        while mcp.connected:
            await asyncio.sleep(0.02)
        assert (await mcp.call_tool("calculator", {"expression": "1"})).is_error
        while not mcp.connected:
            await asyncio.sleep(0.02)
    assert (await mcp.call_tool("calculator", {"expression": "1 + 1"})).text == "2"


async def test_a_server_that_cannot_start_does_not_block_startup():
    service = McpService(StdioServerParameters(command=sys.executable, args=["-c", "exit(1)"]))
    async with asyncio.timeout(15):
        await service.start()
    assert not service.connected
    await service.stop()
