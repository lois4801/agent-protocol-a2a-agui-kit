-- Retrieval & Agent Telemetry Queries (agent-protocol-a2a-agui-kit)
SELECT task_envelope_id, rrf_score, tokens_used
FROM a2a_agui_events
WHERE step_allowed = 1
ORDER BY rrf_score DESC;

SELECT SUM(tokens_used) AS total_tokens, ROUND(SUM(cost_usd), 6) AS total_cost_usd
FROM a2a_agui_events;

SELECT step_allowed, COUNT(*) AS step_count
FROM a2a_agui_events
GROUP BY step_allowed;
