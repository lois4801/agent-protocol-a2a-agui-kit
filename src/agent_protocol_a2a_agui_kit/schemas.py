"""Typed schemas for A2A JSON-RPC 2.0, AG-UI SSE streaming, Tool Governance, and HITL."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class AgUiEventType(str, Enum):
    """Standard Agent-User Interaction (AG-UI) Server-Sent Events types."""

    RUN_STARTED = "RUN_STARTED"
    TEXT_MESSAGE_START = "TEXT_MESSAGE_START"
    TEXT_MESSAGE_CONTENT = "TEXT_MESSAGE_CONTENT"
    TEXT_MESSAGE_END = "TEXT_MESSAGE_END"
    TOOL_CALL_START = "TOOL_CALL_START"
    TOOL_CALL_RESULT = "TOOL_CALL_RESULT"
    APPROVAL_REQUIRED = "APPROVAL_REQUIRED"
    RUN_FINISHED = "RUN_FINISHED"
    RUN_ERROR = "RUN_ERROR"


class ToolRiskLevel(str, Enum):
    """Operational risk tier governing whether HITL approval is mandatory."""

    READ_ONLY = "read_only"
    STATE_MUTATING = "state_mutating"
    EXTERNAL_ACTION = "external_action"


class ApprovalStatus(str, Enum):
    """Lifecycle status of a Human-in-the-Loop (HITL) approval ticket."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"


@dataclass(frozen=True)
class AgentSkill:
    """Discoverable capability advertised inside an A2A Agent Card."""

    skill_id: str
    name: str
    description: str
    input_modes: tuple[str, ...] = ("text",)
    output_modes: tuple[str, ...] = ("text",)

    def __post_init__(self) -> None:
        if not self.skill_id.strip() or not self.name.strip():
            raise ValueError("skill_id and name must be non-empty")


@dataclass(frozen=True)
class AgentCard:
    """Payload served at /.well-known/agent.json for Agent-to-Agent discovery."""

    name: str
    description: str
    url: str
    version: str
    skills: tuple[AgentSkill, ...]
    streaming: bool = True
    protocol_version: str = "0.2.0"

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("name must be non-empty")
        if not (self.url.startswith("https://") or self.url.startswith("http://")):
            raise ValueError("url must start with http:// or https://")
        if not self.skills:
            raise ValueError("skills must contain at least one AgentSkill")


@dataclass(frozen=True)
class JsonRpcRequest:
    """JSON-RPC 2.0 request envelope for A2A task exchange."""

    method: str
    params: dict[str, Any] = field(default_factory=dict)
    request_id: str | int = "1"
    jsonrpc: str = "2.0"

    def __post_init__(self) -> None:
        if self.jsonrpc != "2.0":
            raise ValueError("jsonrpc version must be '2.0'")
        if not self.method.strip():
            raise ValueError("method must be non-empty")


@dataclass(frozen=True)
class JsonRpcError:
    """JSON-RPC 2.0 error object."""

    code: int
    message: str
    data: dict[str, Any] | None = None


@dataclass(frozen=True)
class JsonRpcResponse:
    """JSON-RPC 2.0 response envelope."""

    request_id: str | int | None
    result: dict[str, Any] | None = None
    error: JsonRpcError | None = None
    jsonrpc: str = "2.0"

    def __post_init__(self) -> None:
        if (self.result is None) == (self.error is None):
            raise ValueError("Exactly one of result or error must be populated")


@dataclass(frozen=True)
class AgUiEvent:
    """Typed AG-UI event serialized into an SSE wire frame."""

    event_type: AgUiEventType
    run_id: str
    sequence: int
    payload: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.sequence < 1:
            raise ValueError("sequence must be >= 1")
        if not self.run_id.strip():
            raise ValueError("run_id must be non-empty")


@dataclass(frozen=True)
class ToolPolicy:
    """Governance policy entry for an allowlisted agent tool."""

    tool_name: str
    risk_level: ToolRiskLevel
    required_args: tuple[str, ...] = ()
    requires_hitl: bool = False

    def __post_init__(self) -> None:
        if not self.tool_name.strip():
            raise ValueError("tool_name must be non-empty")


@dataclass(frozen=True)
class ApprovalTicket:
    """Immutable snapshot of a Human-in-the-Loop approval request."""

    ticket_id: str
    tool_name: str
    arguments: dict[str, Any]
    status: ApprovalStatus
    requested_by: str
    decided_by: str | None = None
    reason: str | None = None
