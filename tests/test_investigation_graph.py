from sentinelai.agents.investigation import investigation_graph


def test_investigation_graph_returns_all_agent_outputs() -> None:
    result = investigation_graph.invoke({
        "incident": {
            "severity": "high",
            "service_name": "payment-service",
        },
        "events": [
            {
                "message": "Database connection timeout",
                "attributes": {"db_connections": 100},
            }
        ],
    })

    assert result["triage"]["agent"] == "triage"
    assert result["log_analysis"]["agent"] == "log_investigator"
    assert result["metrics_analysis"]["agent"] == "metrics_analyst"
    assert result["root_cause"]["confidence"] == "medium"
    assert result["recommendation"]["execution_mode"] == "recommendation_only"
