import json

from agent_protocol_a2a_agui_kit.audit import run_audit
from agent_protocol_a2a_agui_kit.cli import main


def test_audit_report_passes() -> None:
    report = run_audit()
    assert report["passed"] is True
    assert report["governance"]["unlisted_tool_blocked"] is True
    assert report["governance"]["hitl_approved_after_decision"] is True
    assert report["agui_sse"]["events_emitted"] == 4


def test_cli_audit_emits_valid_json(capsys) -> None:
    code = main(["audit"])
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["suite"] == "agent-protocol-a2a-agui-kit"
    assert payload["passed"] is True
