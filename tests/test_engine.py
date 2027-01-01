import pytest

from agent_protocol_a2a_agui_kit.a2a import A2ARpcDispatcher, AgentCardRegistry
from agent_protocol_a2a_agui_kit.agui import AgUiSseEmitter
from agent_protocol_a2a_agui_kit.governance import (
    HitlApprovalGate,
    ToolGovernanceAllowlist,
    ToolGovernanceError,
)
from agent_protocol_a2a_agui_kit.schemas import (
    AgentCard,
    AgentSkill,
    AgUiEventType,
    ApprovalStatus,
    ToolPolicy,
    ToolRiskLevel,
)


def test_a2a_agent_card_and_jsonrpc_lifecycle() -> None:
    card = AgentCard(
        name="RouteOps Concierge",
        description="Real-time operational routing concierge",
        url="https://concierge.example.local",
        version="1.0.0",
        skills=(AgentSkill(skill_id="route-status", name="Route Status", description="Check route ETA"),),
    )
    doc = AgentCardRegistry(card).to_well_known_json()
    assert doc["name"] == "RouteOps Concierge"
    assert doc["capabilities"]["streaming"] is True

    dispatcher = A2ARpcDispatcher()
    send_res = dispatcher.dispatch({
        "jsonrpc": "2.0",
        "id": "1",
        "method": "tasks/send",
        "params": {"task_id": "t-42", "message": "Check Route 7"},
    })
    assert send_res.result is not None and send_res.result["status"] == "completed"

    get_res = dispatcher.dispatch({"jsonrpc": "2.0", "id": "2", "method": "tasks/get", "params": {"task_id": "t-42"}})
    assert get_res.result is not None and get_res.result["task_id"] == "t-42"

    bad_res = dispatcher.dispatch({"jsonrpc": "2.0", "id": "3", "method": "tasks/unknown", "params": {}})
    assert bad_res.error is not None and bad_res.error.code == -32601


def test_agui_sse_emitter_roundtrip() -> None:
    emitter = AgUiSseEmitter(run_id="run-99")
    emitter.emit(AgUiEventType.RUN_STARTED, {"agent": "routeops"})
    emitter.emit(AgUiEventType.TEXT_MESSAGE_CONTENT, {"delta": "Route 7 is on time."})
    emitter.emit(AgUiEventType.RUN_FINISHED, {"status": "ok"})

    parsed = AgUiSseEmitter.parse_stream(emitter.stream_text())
    assert [e.event_type for e in parsed] == [
        AgUiEventType.RUN_STARTED,
        AgUiEventType.TEXT_MESSAGE_CONTENT,
        AgUiEventType.RUN_FINISHED,
    ]
    assert [e.sequence for e in parsed] == [1, 2, 3]


def test_tool_allowlist_and_hitl_approval_gate() -> None:
    allowlist = ToolGovernanceAllowlist([
        ToolPolicy(tool_name="lookup_route", risk_level=ToolRiskLevel.READ_ONLY, required_args=("route_id",)),
        ToolPolicy(tool_name="escalate_p1", risk_level=ToolRiskLevel.EXTERNAL_ACTION, required_args=("ticket_id",), requires_hitl=True),
    ])
    p = allowlist.authorize("escalate_p1", {"ticket_id": "INC-7"})
    assert p.requires_hitl is True

    with pytest.raises(ToolGovernanceError, match="not on the governance allowlist"):
        allowlist.authorize("delete_database", {})

    gate = HitlApprovalGate()
    ticket = gate.request_approval("escalate_p1", {"ticket_id": "INC-7"}, requested_by="routeops-agent")
    assert gate.is_approved(ticket.ticket_id) is False

    approved = gate.decide(ticket.ticket_id, approve=True, operator_id="ops-lead-1", reason="Verified P1 SLA breach")
    assert approved.status == ApprovalStatus.APPROVED
    assert gate.is_approved(ticket.ticket_id) is True
