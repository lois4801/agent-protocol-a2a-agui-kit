"""Pure-Python A2A JSON-RPC 2.0, AG-UI SSE streaming, Tool Governance Allowlist, and HITL Approval Gate."""

from .a2a import A2ARpcDispatcher, AgentCardRegistry
from .agui import AgUiSseEmitter
from .audit import run_audit
from .governance import HitlApprovalGate, ToolGovernanceAllowlist, ToolGovernanceError
from .schemas import (
    AgentCard,
    AgentSkill,
    AgUiEvent,
    AgUiEventType,
    ApprovalStatus,
    ApprovalTicket,
    JsonRpcError,
    JsonRpcRequest,
    JsonRpcResponse,
    ToolPolicy,
    ToolRiskLevel,
)

__version__ = "0.1.0"
__all__ = [
    "__version__",
    "A2ARpcDispatcher",
    "AgentCard",
    "AgentCardRegistry",
    "AgentSkill",
    "AgUiEvent",
    "AgUiEventType",
    "AgUiSseEmitter",
    "ApprovalStatus",
    "ApprovalTicket",
    "HitlApprovalGate",
    "JsonRpcError",
    "JsonRpcRequest",
    "JsonRpcResponse",
    "ToolGovernanceAllowlist",
    "ToolGovernanceError",
    "ToolPolicy",
    "ToolRiskLevel",
    "run_audit",
]
