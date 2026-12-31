"""Server-Sent Events (SSE) emitter and parser for AG-UI event streams."""

from __future__ import annotations

import json
from typing import Any

from .schemas import AgUiEvent, AgUiEventType


class AgUiSseEmitter:
    """Emits monotonically sequenced AG-UI SSE frames and supports round-trip parsing."""

    def __init__(self, run_id: str) -> None:
        if not run_id.strip():
            raise ValueError("run_id must be non-empty")
        self.run_id = run_id
        self._seq = 0
        self._frames: list[str] = []

    def emit(self, event_type: AgUiEventType, payload: dict[str, Any] | None = None) -> str:
        self._seq += 1
        event = AgUiEvent(
            event_type=event_type,
            run_id=self.run_id,
            sequence=self._seq,
            payload=dict(payload or {}),
        )
        wire_data = json.dumps(
            {
                "type": event.event_type.value,
                "runId": event.run_id,
                "sequence": event.sequence,
                "payload": event.payload,
            },
            sort_keys=True,
        )
        frame = f"id: {event.sequence}\nevent: {event.event_type.value}\ndata: {wire_data}\n\n"
        self._frames.append(frame)
        return frame

    def stream_text(self) -> str:
        return "".join(self._frames)

    @staticmethod
    def parse_stream(raw_sse: str) -> list[AgUiEvent]:
        events: list[AgUiEvent] = []
        blocks = [b.strip() for b in raw_sse.strip().split("\n\n") if b.strip()]
        for block in blocks:
            data_line = ""
            for line in block.splitlines():
                if line.startswith("data:"):
                    data_line = line[len("data:"):].strip()
            if not data_line:
                continue
            obj = json.loads(data_line)
            events.append(
                AgUiEvent(
                    event_type=AgUiEventType(obj["type"]),
                    run_id=obj["runId"],
                    sequence=int(obj["sequence"]),
                    payload=dict(obj.get("payload") or {}),
                )
            )
        return events
