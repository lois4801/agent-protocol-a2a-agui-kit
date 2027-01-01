import pytest

from agent_protocol_a2a_agui_kit.schemas import (
    AgentCard,
    AgentSkill,
    AgUiEvent,
    AgUiEventType,
    ApprovalStatus,
    JsonRpcError,
    JsonRpcRequest,
    JsonRpcResponse,
    ToolPolicy,
    ToolRiskLevel,
)


def test_agent_card_and_rpc_validation() -> None:
    skill = AgentSkill(skill_id="route-lookup", name="Route Lookup", description="Query route status")
    card = AgentCard(
        name="RouteOps Concierge",
        description="Real-time operational routing assistant",
        url="https://concierge.example.local",
        version="1.0.0",
        skills=(skill,),
    )
    assert card.skills[0].skill_id == "route-lookup"

    with pytest.raises(ValueError, match="url"):
        AgentCard(name="Bad", description="Bad", url="ftp://invalid", version="1.0", skills=(skill,))

    req = JsonRpcRequest(method="tasks/send", params={"task_id": "t-1"}, request_id="req-1")
    assert req.jsonrpc == "2.0"

    with pytest.raises(ValueError, match="Exactly one"):
        JsonRpcResponse(request_id="req-1", result={"ok": True}, error=JsonRpcError(code=-32600, message="Invalid"))


def test_agui_event_and_tool_policy() -> None:
    ev = AgUiEvent(event_type=AgUiEventType.RUN_STARTED, run_id="run-1", sequence=1, payload={"agent": "routeops"})
    assert ev.sequence == 1
    with pytest.raises(ValueError, match="sequence"):
        AgUiEvent(event_type=AgUiEventType.RUN_STARTED, run_id="run-1", sequence=0)

    policy = ToolPolicy(tool_name="escalate_p1", risk_level=ToolRiskLevel.EXTERNAL_ACTION, requires_hitl=True)
    assert policy.requires_hitl is True
    assert ApprovalStatus.PENDING.value == "pending"
