<div align="center">

<img src="assets/hero-banner.svg" alt="agent-protocol-a2a-agui-kit — Midnight Sapphire & Champagne Gold" width="1000">

<br/>

[![CI](https://github.com/lois4801/agent-protocol-a2a-agui-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/agent-protocol-a2a-agui-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-091022?style=flat-square&labelColor=E6B86A)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-1E293B?style=flat-square)
![Tests](https://img.shields.io/badge/tests-22%20passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p><strong>Agent Protocol A2A & AG-UI Kit</strong> — JSON-RPC 2.0 Agent-to-Agent discovery, AG-UI SSE event streaming, allowlisted tool governance, and human-in-the-loop approval gates.</p>

</div>

---

## 1. Architecture & Workflow Visuals

### Visual 1: Architecture Data Flow

<div align="center">
  <img src="assets/architecture-data-flow.gif" alt="agent-protocol-a2a-agui-kit — Architecture Data Flow" width="940">
</div>

**What this visual shows and why it matters:** Incoming user requests move through A2A discovery and JSON-RPC task routing, pass through the Tool Governance Allowlist and HITL Approval Gate for state-mutating actions, and stream structured AG-UI SSE events back to the client with full audit logging.

### Visual 2: Workflow Process

<div align="center">
  <img src="assets/workflow-process.gif" alt="agent-protocol-a2a-agui-kit — Workflow Process" width="940">
</div>

**What this visual shows and why it matters:** Step-by-step execution lifecycle showing agent card registration, task dispatch, human approval verification on high-risk actions, and deterministic completion.

---

## 2. Why This Matters

Multi-agent deployments break down when agents call arbitrary tools without schema contracts, stream unparsable events to frontends, or execute high-risk actions without human sign-off. This kit provides deterministic A2A agent cards, structured AG-UI Server-Sent Events, strict tool allowlists, and stateful HITL approval gates with zero runtime dependencies.

---

## 3. Module & Capability Matrix

| Module | Core Primitives | Guarantees & Failure Modes Handled |
| --- | --- | --- |
| `a2a.py` | AgentCardRegistry, A2ARpcDispatcher | Well-known discovery cards, JSON-RPC 2.0 task lifecycle (tasks/send, tasks/get, tasks/cancel), strict method error codes |
| `agui.py` | AgUiSseEmitter | Monotonic sequence-numbered AG-UI SSE emission and lossless stream parsing |
| `governance.py` | ToolGovernanceAllowlist, HitlApprovalGate | Risk-tiered tool authorization, required argument enforcement, pending/approved/rejected HITL tickets |
| `schemas.py` | AgentCard, AgUiEvent, ToolPolicy | Strongly validated protocol schemas and risk enums |
| `audit.py / cli.py` | run_audit, agent-protocol-kit | End-to-end synthetic protocol verification and structured JSON CLI audit |

---

## 4. Quickstart & Runnable Walkthrough

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
agent-protocol-kit audit
```

---

## 5. Verification & Quality Summary

| Check | Status | Details |
| --- | --- | --- |
| Automated Test Suite | Passing (`22` tests) | Covers core paths, boundary conditions, failure/recovery, adversarial inputs, and CLI smoke tests |
| Visual Identity | Bespoke Luxury Theme | `Midnight Sapphire & Champagne Gold` animated SVG hero (`assets/hero-banner.svg`) + animated workflow visual(s) |
| Runtime Footprint | `0 runtime` | Deterministic, local-first execution with reproducible seeds |
| Security & IP Hygiene | Verified (`0` leaks) | Zero secrets, zero private URLs, zero external credentials — see [`SECURITY.md`](SECURITY.md) |

---

## 6. Security & Scope Boundary

This repository is strictly a **standalone, synthetic open-source reference kit** designed for reproducible engineering verification, architecture evaluation, and CI testing. It contains **no production credentials, no private endpoints, and no proprietary application internals**. See [`SECURITY.md`](SECURITY.md) for responsible disclosure guidelines and [`LICENSE`](LICENSE) for MIT licensing terms.
## Multi-Language Implementations

Alongside the primary Python package in `src/`, this repository includes native, zero-dependency ports of its core domain engine under `implementations/`:

| Language | Folder | Local Verification Command |
| :--- | :--- | :--- |
| **TypeScript** | `implementations/typescript/` | `node --test implementations/typescript/index.test.ts` |
| **Go** | `implementations/go/` | `cd implementations/go && go test ./...` |
| **Java 21** | `implementations/java/` | `javac implementations/java/*.java && java -cp implementations/java CoreEngineTest` |
| **C11** | `implementations/c/` | `gcc -std=c11 -Wall -Wextra -Werror implementations/c/test_core.c -o /tmp/test_core && /tmp/test_core` |
| **C# / .NET 8** | `implementations/csharp/` | `dotnet test implementations/csharp/CoreEngine.csproj` |
| **SQLite SQL** | `implementations/sql/` | `sqlite3 :memory: < implementations/sql/schema.sql` |
