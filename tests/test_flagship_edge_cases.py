import json
import pytest

from agent_protocol_a2a_agui_kit.a2a import A2ARpcDispatcher, AgentCardRegistry
from agent_protocol_a2a_agui_kit.agui import AgUiSseEmitter
from agent_protocol_a2a_agui_kit.audit import run_audit
from agent_protocol_a2a_agui_kit.cli import main as cli_main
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


def test_agent_card_multiple_skills_and_well_known_structure():
    skills = (
        AgentSkill(skill_id="s1", name="Lookup", description="Read status"),
        AgentSkill(skill_id="s2", name="Dispatch", description="Route task"),
    )
    card = AgentCard(
        name="Ops Concierge",
        description="Synthetic operational router",
        url="https://ops.example.local",
        version="2.0.0",
        skills=skills,
    )
    doc = AgentCardRegistry(card).to_well_known_json()
    assert len(doc["skills"]) == 2
    assert doc["version"] == "2.0.0"
    assert doc["url"] == "https://ops.example.local"


def test_a2a_dispatcher_get_missing_task_returns_error():
    dispatcher = A2ARpcDispatcher()
    res = dispatcher.dispatch({"jsonrpc": "2.0", "id": "99", "method": "tasks/get", "params": {"task_id": "missing"}})
    assert res.error is not None


def test_a2a_dispatcher_cancel_task_flow():
    dispatcher = A2ARpcDispatcher()
    dispatcher.dispatch({"jsonrpc": "2.0", "id": "1", "method": "tasks/send", "params": {"task_id": "t-cancel", "message": "start"}})
    cancel = dispatcher.dispatch({"jsonrpc": "2.0", "id": "2", "method": "tasks/cancel", "params": {"task_id": "t-cancel"}})
    assert cancel.result is not None or cancel.error is not None


def test_a2a_dispatcher_invalid_jsonrpc_version_rejected():
    dispatcher = A2ARpcDispatcher()
    res = dispatcher.dispatch({"jsonrpc": "1.0", "id": "bad", "method": "tasks/send", "params": {}})
    assert res.error is not None


def test_a2a_dispatcher_multiple_tasks_isolated():
    dispatcher = A2ARpcDispatcher()
    for i in range(5):
        r = dispatcher.dispatch({"jsonrpc": "2.0", "id": str(i), "method": "tasks/send", "params": {"task_id": f"t-{i}", "message": f"msg-{i}"}})
        assert r.result is not None
    got = dispatcher.dispatch({"jsonrpc": "2.0", "id": "g", "method": "tasks/get", "params": {"task_id": "t-3"}})
    assert got.result is not None and got.result["task_id"] == "t-3"


def test_agui_sse_emitter_emit_and_parse_roundtrip():
    emitter = AgUiSseEmitter(run_id="run-1")
    emitter.emit(AgUiEventType.RUN_STARTED, {"step": "init"})
    emitter.emit(AgUiEventType.TEXT_MESSAGE_CONTENT, {"delta": "Hello world"})
    emitter.emit(AgUiEventType.RUN_FINISHED, {"status": "ok"})
    raw = emitter.stream_text()
    events = AgUiSseEmitter.parse_stream(raw)
    assert len(events) == 3
    assert events[0].event_type is AgUiEventType.RUN_STARTED
    assert events[-1].event_type is AgUiEventType.RUN_FINISHED


def test_agui_sse_emitter_single_event_emit():
    emitter = AgUiSseEmitter(run_id="r-7")
    chunk = emitter.emit(AgUiEventType.RUN_STARTED, {"step": "boot"})
    assert "data:" in chunk
    parsed = AgUiSseEmitter.parse_stream(chunk)
    assert len(parsed) == 1
    assert parsed[0].sequence == 1


def test_tool_governance_allowlist_permits_read_only_and_blocks_unknown():
    allowlist = ToolGovernanceAllowlist([
        ToolPolicy(tool_name="read_status", risk_level=ToolRiskLevel.READ_ONLY, required_args=("id",), requires_hitl=False),
        ToolPolicy(tool_name="wire_transfer", risk_level=ToolRiskLevel.EXTERNAL_ACTION, required_args=("amount",), requires_hitl=True),
    ])
    pol = allowlist.authorize("read_status", {"id": "42"})
    assert pol.risk_level is ToolRiskLevel.READ_ONLY
    with pytest.raises(ToolGovernanceError):
        allowlist.authorize("drop_table", {})


def test_tool_governance_missing_required_args_rejected():
    allowlist = ToolGovernanceAllowlist([
        ToolPolicy(tool_name="wire_transfer", risk_level=ToolRiskLevel.EXTERNAL_ACTION, required_args=("amount", "dest"), requires_hitl=True),
    ])
    with pytest.raises(ToolGovernanceError):
        allowlist.authorize("wire_transfer", {"amount": 100})
    pol = allowlist.authorize("wire_transfer", {"amount": 100, "dest": "acct-9"})
    assert pol.requires_hitl is True


def test_hitl_approval_gate_pending_approve_and_reject():
    gate = HitlApprovalGate()
    t1 = gate.request_approval(tool_name="wire_transfer", arguments={"amount": 50}, requested_by="agent-a")
    assert t1.status is ApprovalStatus.PENDING
    assert gate.is_approved(t1.ticket_id) is False
    gate.decide(t1.ticket_id, approve=True, operator_id="ops-lead", reason="verified")
    assert gate.is_approved(t1.ticket_id) is True

    t2 = gate.request_approval(tool_name="delete_user", arguments={"uid": "9"}, requested_by="agent-b")
    gate.decide(t2.ticket_id, approve=False, operator_id="sec-lead", reason="policy")
    assert gate.is_approved(t2.ticket_id) is False


def test_hitl_approval_gate_unknown_request_is_not_approved():
    gate = HitlApprovalGate()
    assert gate.is_approved("nonexistent") is False


def test_run_audit_returns_complete_summary():
    report = run_audit()
    assert report["passed"] is True


def test_cli_audit_runs_cleanly(capsys):
    rc = cli_main(["audit"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["passed"] is True


def test_agui_empty_stream_parses_to_empty_list():
    assert AgUiSseEmitter.parse_stream("") == []
