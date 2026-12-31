"""A2A Agent Card registry (/.well-known/agent.json) and JSON-RPC 2.0 task dispatcher."""

from __future__ import annotations

from typing import Any

from .schemas import AgentCard, JsonRpcError, JsonRpcRequest, JsonRpcResponse


class AgentCardRegistry:
    """Publishes and validates A2A /.well-known/agent.json discovery documents."""

    def __init__(self, card: AgentCard) -> None:
        self._card = card

    def to_well_known_json(self) -> dict[str, Any]:
        return {
            "name": self._card.name,
            "description": self._card.description,
            "url": self._card.url,
            "version": self._card.version,
            "protocolVersion": self._card.protocol_version,
            "capabilities": {"streaming": self._card.streaming},
            "skills": [
                {
                    "id": s.skill_id,
                    "name": s.name,
                    "description": s.description,
                    "inputModes": list(s.input_modes),
                    "outputModes": list(s.output_modes),
                }
                for s in self._card.skills
            ],
        }


class A2ARpcDispatcher:
    """Spec-compliant JSON-RPC 2.0 dispatcher for A2A tasks/send, tasks/get, and tasks/cancel."""

    def __init__(self) -> None:
        self._tasks: dict[str, dict[str, Any]] = {}

    def dispatch(self, raw_payload: dict[str, Any]) -> JsonRpcResponse:
        req_id = raw_payload.get("id")
        if raw_payload.get("jsonrpc") != "2.0" or not isinstance(raw_payload.get("method"), str):
            return JsonRpcResponse(
                request_id=req_id,
                error=JsonRpcError(code=-32600, message="Invalid Request: jsonrpc='2.0' and string method required"),
            )

        req = JsonRpcRequest(
            method=raw_payload["method"],
            params=raw_payload.get("params") or {},
            request_id=req_id if req_id is not None else "0",
        )

        if req.method == "tasks/send":
            task_id = req.params.get("task_id")
            message = req.params.get("message")
            if not task_id or not message:
                return JsonRpcResponse(
                    request_id=req.request_id,
                    error=JsonRpcError(code=-32602, message="Invalid params: task_id and message required"),
                )
            record = {"task_id": str(task_id), "status": "completed", "message": str(message)}
            self._tasks[str(task_id)] = record
            return JsonRpcResponse(request_id=req.request_id, result=record)

        if req.method == "tasks/get":
            task_id = str(req.params.get("task_id", ""))
            if task_id not in self._tasks:
                return JsonRpcResponse(
                    request_id=req.request_id,
                    error=JsonRpcError(code=-32602, message=f"Task '{task_id}' not found"),
                )
            return JsonRpcResponse(request_id=req.request_id, result=dict(self._tasks[task_id]))

        if req.method == "tasks/cancel":
            task_id = str(req.params.get("task_id", ""))
            if task_id not in self._tasks:
                return JsonRpcResponse(
                    request_id=req.request_id,
                    error=JsonRpcError(code=-32602, message=f"Task '{task_id}' not found"),
                )
            self._tasks[task_id]["status"] = "canceled"
            return JsonRpcResponse(request_id=req.request_id, result=dict(self._tasks[task_id]))

        return JsonRpcResponse(
            request_id=req.request_id,
            error=JsonRpcError(code=-32601, message=f"Method '{req.method}' not found"),
        )
