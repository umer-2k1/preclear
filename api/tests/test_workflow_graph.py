from langgraph.graph import END

from app.workflow.graph import GRAPH, route


def test_route_picks_agent_by_stage():
    assert route("coverage", "agent_working") == "coverage"
    assert route("evidence", "agent_working") == "evidence"
    assert route("policy_match", "agent_working") == "policy_match"
    assert route("prepare", "agent_working") == "prepare"
    assert route("submit", "agent_working") == "submit"
    assert route("follow_up", "payer_pended") == "follow_up"
    assert route("follow_up", "denied") == "follow_up"
    assert route("follow_up", "needs_review") == END
    assert route("schedule", "agent_working") == "schedule"


def test_route_ends_at_gates_and_unbuilt_stages():
    assert route("coverage", "needs_review") == END
    assert route("closed", "no_auth_needed") == END
    assert route("human_review", "needs_review") == END  # waits for a person
    assert route(None, None) == END


def test_graph_has_agent_nodes():
    nodes = set(GRAPH.get_graph().nodes)
    assert {"load", "coverage", "evidence", "policy_match", "prepare", "submit", "schedule"} <= nodes
