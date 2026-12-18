from datetime import datetime
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints


class Row(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class GuestOut(Row):
    id: str
    created_at: datetime


class SessionRename(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


class MessageIn(BaseModel):
    content: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=8000)]


class SessionOut(Row):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime


class MessageOut(Row):
    id: int
    role: Literal["user", "assistant"]
    content: str
    error: str | None
    created_at: datetime


class ToolCallOut(Row):
    id: int
    session_id: str
    message_id: int
    name: str
    arguments: dict[str, Any]
    result: str
    is_error: bool
    duration_ms: int
    created_at: datetime


class ToolLogOut(ToolCallOut):
    session_title: str


class TokenTotals(BaseModel):
    input_tokens: int
    output_tokens: int
    total_tokens: int


class SessionDetail(SessionOut):
    messages: list[MessageOut]
    tool_calls: list[ToolCallOut]
    tokens: TokenTotals


class SessionUsage(SessionOut, TokenTotals):
    message_count: int
    tool_call_count: int


class UsageOut(BaseModel):
    session_count: int
    message_count: int
    tool_call_count: int
    ai_call_count: int
    tokens: TokenTotals
    deleted_session_tokens: int
    sessions: list[SessionUsage]


class ToolInfo(BaseModel):
    name: str
    description: str


class StatusOut(BaseModel):
    ai_configured: bool
    model: str
    mcp_connected: bool
    tools: list[ToolInfo]
