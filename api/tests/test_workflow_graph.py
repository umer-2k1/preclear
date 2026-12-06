from langgraph.graph import END

from app.workflow.graph import GRAPH, route


def test_route_picks_agent_by_stage():
    assert route("coverage", "agent_working") == "coverage"
    assert route("evidence", "agent_working") == "evidence"
    assert route("policy_match", "agent_working") == "policy_match"


def test_route_ends_at_gates_and_unbuilt_stages():
    assert route("coverage", "needs_review") == END
    assert route("closed", "no_auth_needed") == END
    assert route("prepare", "agent_working") == END  # SPEC-008
    assert route(None, None) == END


def test_graph_has_agent_nodes():
    nodes = set(GRAPH.get_graph().nodes)
    assert {"load", "coverage", "evidence", "policy_match"} <= nodes
