"""Tool governance allowlist and Human-in-the-Loop (HITL) approval gate."""

from __future__ import annotations

import secrets
from typing import Any

from .schemas import ApprovalStatus, ApprovalTicket, ToolPolicy


class ToolGovernanceError(PermissionError):
    """Raised when an agent attempts to call an unlisted or invalidly parameterized tool."""


class ToolGovernanceAllowlist:
    """Enforces explicit tool allowlisting and required argument validation."""

    def __init__(self, policies: list[ToolPolicy]) -> None:
        self._policies: dict[str, ToolPolicy] = {p.tool_name: p for p in policies}

    def authorize(self, tool_name: str, arguments: dict[str, Any]) -> ToolPolicy:
        policy = self._policies.get(tool_name)
        if policy is None:
            raise ToolGovernanceError(f"Tool '{tool_name}' is not on the governance allowlist")
        missing = [arg for arg in policy.required_args if arg not in arguments or arguments[arg] in (None, "")]
        if missing:
            raise ToolGovernanceError(f"Tool '{tool_name}' missing required arguments: {', '.join(missing)}")
        return policy


class HitlApprovalGate:
    """Blocks high-risk tool execution until an explicit human operator approves the ticket."""

    def __init__(self) -> None:
        self._tickets: dict[str, ApprovalTicket] = {}

    def request_approval(self, tool_name: str, arguments: dict[str, Any], requested_by: str) -> ApprovalTicket:
        ticket_id = f"apr-{secrets.token_hex(4)}"
        ticket = ApprovalTicket(
            ticket_id=ticket_id,
            tool_name=tool_name,
            arguments=dict(arguments),
            status=ApprovalStatus.PENDING,
            requested_by=requested_by,
        )
        self._tickets[ticket_id] = ticket
        return ticket

    def decide(self, ticket_id: str, approve: bool, operator_id: str, reason: str = "") -> ApprovalTicket:
        current = self._tickets.get(ticket_id)
        if current is None:
            raise KeyError(f"Approval ticket '{ticket_id}' not found")
        if current.status != ApprovalStatus.PENDING:
            raise ValueError(f"Ticket '{ticket_id}' already decided with status '{current.status.value}'")
        updated = ApprovalTicket(
            ticket_id=current.ticket_id,
            tool_name=current.tool_name,
            arguments=dict(current.arguments),
            status=ApprovalStatus.APPROVED if approve else ApprovalStatus.REJECTED,
            requested_by=current.requested_by,
            decided_by=operator_id,
            reason=reason or ("approved by operator" if approve else "rejected by operator"),
        )
        self._tickets[ticket_id] = updated
        return updated

    def is_approved(self, ticket_id: str) -> bool:
        ticket = self._tickets.get(ticket_id)
        return ticket is not None and ticket.status == ApprovalStatus.APPROVED
