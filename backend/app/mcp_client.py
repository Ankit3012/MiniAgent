import asyncio
import logging
import sys
from dataclasses import dataclass
from time import perf_counter
from typing import Any

from mcp import Client, StdioServerParameters

from .config import BACKEND_DIR

log = logging.getLogger("uvicorn.error")

SERVER = StdioServerParameters(
    command=sys.executable, args=["-m", "mcp_server.server"], cwd=BACKEND_DIR
)


@dataclass(frozen=True)
class McpTool:
    name: str
    description: str
    input_schema: dict[str, Any]


@dataclass(frozen=True)
class ToolResult:
    text: str
    is_error: bool
    duration_ms: int


class McpService:
    """Keeps one connection to the MCP server and reopens it after a failure.

    One background task opens and closes the connection, because the SDK needs both to
    happen in the same task. Requests only use the open client.
    """

    def __init__(
        self,
        server: StdioServerParameters = SERVER,
        retry_seconds: float = 2,
        call_timeout: float = 20,
        ping_seconds: float = 15,
    ):
        self._server = server
        self._retry_seconds = retry_seconds
        self._call_timeout = call_timeout
        self._ping_seconds = ping_seconds
        self._client: Client | None = None
        self._broken = asyncio.Event()
        self._first_attempt = asyncio.Event()
        self._task: asyncio.Task | None = None
        self.tools: list[McpTool] = []

    @property
    def connected(self) -> bool:
        return self._client is not None

    async def start(self) -> None:
        """Start connecting, and wait until the first attempt has worked or failed."""
        self._task = asyncio.create_task(self._supervise())
        await self._first_attempt.wait()

    async def stop(self) -> None:
        if self._task:
            self._task.cancel()
            await asyncio.gather(self._task, return_exceptions=True)

    async def _supervise(self) -> None:
        while True:
            try:
                async with Client(self._server, read_timeout_seconds=self._call_timeout) as client:
                    listed = await client.list_tools()
                    self.tools = [
                        McpTool(t.name, t.description or "", t.input_schema) for t in listed.tools
                    ]
                    self._broken.clear()
                    self._client = client
                    self._first_attempt.set()
                    log.info("MCP server connected: %s", ", ".join(t.name for t in self.tools))
                    await self._until_broken(client)
            except Exception as exc:
                log.warning("MCP connection failed: %r", exc)
            finally:
                self._client = None
                self.tools = []
                self._first_attempt.set()
            await asyncio.sleep(self._retry_seconds)

    async def _until_broken(self, client: Client) -> None:
        while not self._broken.is_set():
            try:
                await asyncio.wait_for(self._broken.wait(), self._ping_seconds)
            except TimeoutError:
                await client.list_tools(cache_mode="bypass")

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> ToolResult:
        started = perf_counter()

        def result(text: str, is_error: bool) -> ToolResult:
            return ToolResult(text, is_error, round((perf_counter() - started) * 1000))

        client = self._client
        if client is None:
            return result("The tool server is not available.", True)
        try:
            response = await client.call_tool(name, arguments)
        except Exception as exc:
            log.warning("MCP call to %s failed: %r", name, exc)
            self._broken.set()
            return result("The tool server did not respond.", True)
        text = "\n".join(part.text for part in response.content if part.type == "text")
        return result(text, bool(response.is_error))
