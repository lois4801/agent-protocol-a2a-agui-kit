-- A2A Task Envelope & AG-UI Event Stream Sequencer — SQLite Schema & Synthetic Trace Seed (agent-protocol-a2a-agui-kit)
CREATE TABLE IF NOT EXISTS a2a_agui_events (
    trace_id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_envelope_id TEXT NOT NULL,
    rrf_score REAL NOT NULL,
    tokens_used INTEGER NOT NULL,
    cost_usd REAL NOT NULL,
    step_allowed INTEGER NOT NULL CHECK (step_allowed IN (0, 1)),
    recorded_at TEXT NOT NULL
);

INSERT INTO a2a_agui_events (task_envelope_id, rrf_score, tokens_used, cost_usd, step_allowed, recorded_at) VALUES
('node-doc-a', 0.0328, 60, 0.00012, 1, '2027-01-01T12:00:00Z'),
('node-doc-b', 0.0241, 50, 0.00010, 1, '2027-01-01T12:01:00Z'),
('node-doc-c', 0.0195, 30, 0.00006, 1, '2027-01-01T12:02:00Z'),
('node-blocked', 0.0000, 0, 0.00000, 0, '2027-01-01T12:03:00Z');
