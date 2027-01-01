"""End-to-end audit runner verifying A2A JSON-RPC 2.0, AG-UI SSE streaming, Tool Governance, and HITL."""

from __future__ import annotations

from typing import Any

from .a2a import A2ARpcDispatcher, AgentCardRegistry
from .agui import AgUiSseEmitter
from .governance import HitlApprovalGate, ToolGovernanceAllowlist, ToolGovernanceError
from .schemas import (
    AgentCard,
    AgentSkill,
    AgUiEventType,
    ApprovalStatus,
    ToolPolicy,
    ToolRiskLevel,
)


def run_audit() -> dict[str, Any]:
    card = AgentCard(
        name="RouteOps Concierge",
        description="Real-time operational routing concierge",
        url="https://concierge.example.local",
        version="1.0.0",
        skills=(AgentSkill(skill_id="route-status", name="Route Status", description="Lookup live route ETA"),),
    )
    well_known = AgentCardRegistry(card).to_well_known_json()

    dispatcher = A2ARpcDispatcher()
    send_res = dispatcher.dispatch({
        "jsonrpc": "2.0",
        "id": "rpc-1",
        "method": "tasks/send",
        "params": {"task_id": "t-100", "message": "Escalate P1 route outage"},
    })
    get_res = dispatcher.dispatch({"jsonrpc": "2.0", "id": "rpc-2", "method": "tasks/get", "params": {"task_id": "t-100"}})

    allowlist = ToolGovernanceAllowlist([
        ToolPolicy(tool_name="lookup_route", risk_level=ToolRiskLevel.READ_ONLY, required_args=("route_id",)),
        ToolPolicy(
            tool_name="escalate_p1",
            risk_level=ToolRiskLevel.EXTERNAL_ACTION,
            required_args=("ticket_id",),
            requires_hitl=True,
        ),
    ])
    unlisted_blocked = False
    try:
        allowlist.authorize("drop_records", {})
    except ToolGovernanceError:
        unlisted_blocked = True

    policy = allowlist.authorize("escalate_p1", {"ticket_id": "INC-100"})
    gate = HitlApprovalGate()
    ticket = gate.request_approval(policy.tool_name, {"ticket_id": "INC-100"}, requested_by="routeops-agent")
    pre_approval = gate.is_approved(ticket.ticket_id)
    decided = gate.decide(ticket.ticket_id, approve=True, operator_id="ops-supervisor", reason="Confirmed P1 outage")
    post_approval = gate.is_approved(ticket.ticket_id)

    emitter = AgUiSseEmitter(run_id="run-100")
    emitter.emit(AgUiEventType.RUN_STARTED, {"agent": card.name})
    emitter.emit(AgUiEventType.APPROVAL_REQUIRED, {"ticket_id": ticket.ticket_id, "tool": policy.tool_name})
    emitter.emit(AgUiEventType.TOOL_CALL_RESULT, {"ticket_id": ticket.ticket_id, "status": decided.status.value})
    emitter.emit(AgUiEventType.RUN_FINISHED, {"ok": True})
    parsed_events = AgUiSseEmitter.parse_stream(emitter.stream_text())

    passed = (
        well_known["capabilities"]["streaming"] is True
        and send_res.result is not None
        and get_res.result is not None
        and unlisted_blocked is True
        and pre_approval is False
        and decided.status == ApprovalStatus.APPROVED
        and post_approval is True
        and len(parsed_events) == 4
    )
    return {
        "suite": "agent-protocol-a2a-agui-kit",
        "passed": passed,
        "a2a": {
            "agent_name": well_known["name"],
            "task_status": get_res.result["status"] if get_res.result else None,
        },
        "governance": {
            "unlisted_tool_blocked": unlisted_blocked,
            "hitl_blocked_before_approval": not pre_approval,
            "hitl_approved_after_decision": post_approval,
        },
        "agui_sse": {
            "events_emitted": len(parsed_events),
            "event_types": [e.event_type.value for e in parsed_events],
        },
    }
