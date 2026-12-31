<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <img src="assets/hero-light.svg" alt="agent-protocol-a2a-agui-kit — A2A JSON-RPC 2.0, AG-UI SSE Streaming, Tool Allowlist, and HITL Gate" width="1000">
</picture>

<br/>

[![CI](https://github.com/lois4801/agent-protocol-a2a-agui-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/agent-protocol-a2a-agui-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-0E7490?style=flat-square)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-BE123C?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)
[![Live Apps](https://img.shields.io/badge/Live%20Apps-Wayline%20%26%20SLAGuard-0891B2?style=flat-square)](https://wayline.lodeeka.com)

<p>A pure-Python protocol and governance package for production agent systems: <strong>Agent-to-Agent (A2A)</strong> <code>/.well-known/agent.json</code> discovery and <strong>JSON-RPC 2.0</strong> task routing, <strong>Agent-User Interaction (AG-UI)</strong> <strong>Server-Sent Events (SSE)</strong> streaming, <strong>Tool Governance Allowlists</strong>, and <strong>Human-in-the-Loop (HITL)</strong> operator approval gates.</p>

</div>

<img src="assets/divider.svg" alt="" width="100%">

> [!TIP]
> **Recruiter quick check:** browse the 4 scoped [Merged Pull Requests](https://github.com/lois4801/agent-protocol-a2a-agui-kit/pulls?q=is%3Apr+is%3Amerged), confirm Continuous Integration (CI) is green, then inspect the live protocol and approval workflows in [Wayline AI](https://wayline.lodeeka.com) and [SLAGuard](https://jay-lois-slaguard-production.up.railway.app/overview).

## 1. What This Repository Is For (Plain English)

Autonomous software agents become unsafe when they call unverified tools, execute high-impact actions without human sign-off, or speak proprietary wire formats that other systems cannot interoperate with.

`agent-protocol-a2a-agui-kit` implements four open, testable protocol primitives in pure Python:

1. **A2A Agent Card & JSON-RPC 2.0 Dispatcher**: Publishes `/.well-known/agent.json` skill manifests and dispatches `tasks/send`, `tasks/get`, and `tasks/cancel` with strict JSON-RPC 2.0 error codes (`-32600`, `-32601`, `-32602`).
2. **AG-UI Server-Sent Events (SSE) Emitter & Parser**: Streams monotonically sequenced `RUN_STARTED`, `TEXT_MESSAGE_CONTENT`, `APPROVAL_REQUIRED`, `TOOL_CALL_RESULT`, and `RUN_FINISHED` wire frames with round-trip parsing.
3. **Tool Governance Allowlist**: Rejects any unlisted tool or missing required parameter before execution, tagging each tool as `READ_ONLY`, `STATE_MUTATING`, or `EXTERNAL_ACTION`.
4. **Human-in-the-Loop (HITL) Approval Gate**: Pauses high-risk tool calls in a `PENDING` state until a named human operator explicitly records `APPROVED` or `REJECTED` with an audit reason.

---

## 2. Workflow Process (Animated Visual)

<div align="center">
  <img src="assets/workflow-process.gif" alt="A2A JSON-RPC 2.0, Tool Governance, HITL Approval Gate, and AG-UI SSE Workflow Process" width="900">
</div>

**Plain-English Explanation:** External clients discover **Wayline AI** via its `/.well-known/agent.json` Agent Card and submit structured tasks over **JSON-RPC 2.0**. Before any tool runs, the **Tool Governance Allowlist** verifies the tool name and required arguments. If the action carries external risk (such as escalating a P1 incident), the **HITL Approval Gate** routes an immutable ticket to **SLAGuard** for human operator sign-off while streaming real-time progress frames back to the user interface over **AG-UI Server-Sent Events (SSE)**.

---

## 3. Architecture & Data Flow (Animated Visual)

<div align="center">
  <img src="assets/architecture-data-flow.gif" alt="Agent Protocol and Human Governance Event Data Flow" width="900">
</div>

**Plain-English Explanation:** Peer agents and user interfaces exchange validated JSON-RPC envelopes with the **Wayline AI** protocol layer. Every tool invocation passes through the policy engine (`READ_ONLY` vs `STATE_MUTATING` vs `EXTERNAL_ACTION`). High-risk actions pause in the **SLAGuard** operator queue (`PENDING → APPROVED / REJECTED`) with operator identity attached, and every lifecycle transition is streamed as wire-valid SSE frames and verified by the CLI audit gate.

---

## 4. Where It Is Applied in the Live Lodeeka Suite

> [!IMPORTANT]
> This public repository isolates the generic protocol, allowlist, and HITL state-machine primitives. Private commercial Lodeeka source code and tenant data are not included here.

| Live Lodeeka App | Role in Ecosystem | How This Layer Applies | Live URL |
| --- | --- | --- | --- |
| **Wayline AI** | Bilingual AI Concierge | Live A2A Agent Card (`/.well-known/agent.json`), JSON-RPC 2.0 endpoint (`/api/a2a/rpc`), and AG-UI SSE stream (`/api/agui/stream`). | [wayline.lodeeka.com](https://wayline.lodeeka.com) |
| **SLAGuard** | SLA & HITL Operations | Human-in-the-Loop operator approval queue (`/api/approvals`) and immutable audit trail for high-risk escalations. | [jay-lois-slaguard-production.up.railway.app/overview](https://jay-lois-slaguard-production.up.railway.app/overview) |
| **Jay Lois Portfolio Hub** | Live Engineering Showcase | Full architecture, role-aligned proof matrix, and interactive benchmarks. | [engrjaylois.lodeeka.com](https://engrjaylois.lodeeka.com) |

---

## 5. Quickstart & Sample Audit Output

```bash
pip install -e ".[dev]"
pytest -v
agent-protocol-kit audit
```

<details>
<summary><strong>Click to inspect sample JSON audit report emitted by <code>agent-protocol-kit audit</code></strong></summary>

```json
{
  "suite": "agent-protocol-a2a-agui-kit",
  "passed": true,
  "a2a": {
    "agent_name": "Wayline Concierge",
    "task_status": "completed"
  },
  "governance": {
    "unlisted_tool_blocked": true,
    "hitl_blocked_before_approval": true,
    "hitl_approved_after_decision": true
  },
  "agui_sse": {
    "events_emitted": 4,
    "event_types": [
      "RUN_STARTED",
      "APPROVAL_REQUIRED",
      "TOOL_CALL_RESULT",
      "RUN_FINISHED"
    ]
  }
}
```

</details>

---

## 6. Design Decisions, Tradeoffs & Known Limitations

- **Default-deny tool governance**: Tools must be explicitly registered in `ToolGovernanceAllowlist` with required argument names; any unlisted tool raises `ToolGovernanceError` immediately.
- **Immutable approval decisions**: Once an `ApprovalTicket` transitions from `PENDING` to `APPROVED` or `REJECTED`, the gate forbids re-deciding the same ticket ID to preserve audit integrity.
- **Honest scope note**: This kit implements the synchronous wire envelopes, SSE framing, allowlist checks, and in-memory HITL state machine with zero framework lock-in; production deployments mount these handlers inside FastAPI/Starlette or Elysia HTTP servers backed by persistent SQLite/PostgreSQL queues.

---

## 7. Logical Pull Request (PR) Breakdown

| PR | Branch | Scope | Link |
| --- | --- | --- | --- |
| **PR #1** | `feat/core-schemas` | Typed A2A Agent Card, JSON-RPC 2.0, AG-UI event, tool policy, and HITL ticket schemas | [View PR #1](https://github.com/lois4801/agent-protocol-a2a-agui-kit/pull/1) |
| **PR #2** | `feat/core-engine` | A2A JSON-RPC dispatcher, AG-UI SSE emitter/parser, tool allowlist, and HITL approval gate | [View PR #2](https://github.com/lois4801/agent-protocol-a2a-agui-kit/pull/2) |
| **PR #3** | `feat/cli-and-audit` | End-to-end JSON audit runner, `agent-protocol-kit` CLI entrypoint, and integration tests | [View PR #3](https://github.com/lois4801/agent-protocol-a2a-agui-kit/pull/3) |
| **PR #4** | `docs/animated-readme-and-architecture` | Dark/Light animated SVG hero banners, 2 studio-grade animated GIFs, and executive README | [View PR #4](https://github.com/lois4801/agent-protocol-a2a-agui-kit/pull/4) |
