import pytest
from cx_agent_type_router.core import *

def sig(**kw):
    base = dict(name="Task", latency_budget_ms=2000, planning_steps=1,
                needs_feedback_learning=False, collaborators=0)
    base.update(kw); return TaskSignals(**base)

def test_reactive_for_fast_simple():
    assert route_task(sig(latency_budget_ms=300, planning_steps=0)).agent_type == "reactive"
def test_deliberative_for_many_steps():
    assert route_task(sig(planning_steps=6)).agent_type == "deliberative"
def test_deliberative_for_ambiguity():
    assert route_task(sig(ambiguity=0.8)).agent_type == "deliberative"
def test_deliberative_for_many_tools():
    assert route_task(sig(tool_count=5)).agent_type == "deliberative"
def test_learning_when_feedback_and_time():
    assert route_task(sig(needs_feedback_learning=True, latency_budget_ms=60000)).agent_type == "learning"
def test_multi_agent_needs_collaborators_and_planning():
    assert route_task(sig(collaborators=3, planning_steps=5)).agent_type == "multi_agent"
def test_collaborators_alone_not_multi():
    assert route_task(sig(collaborators=3, planning_steps=1)).agent_type != "multi_agent"
def test_planning_alone_not_multi():
    assert route_task(sig(collaborators=0, planning_steps=8)).agent_type == "deliberative"
def test_learning_blocked_by_tight_latency():
    d = route_task(sig(needs_feedback_learning=True, latency_budget_ms=300, planning_steps=0))
    assert d.agent_type == "reactive"
    assert any("latency" in r for r in d.reasons)
def test_requested_type_cannot_bypass_signals():
    d = route_task(sig(latency_budget_ms=300, planning_steps=0, requested_type="multi_agent"))
    assert d.agent_type == "reactive" and d.override_rejected
def test_matching_request_not_rejected():
    d = route_task(sig(latency_budget_ms=300, planning_steps=0, requested_type="reactive"))
    assert not d.override_rejected
def test_reasons_and_fallback_present():
    d = route_task(sig(planning_steps=6))
    assert d.reasons and d.fallback in AGENT_TYPES and d.fallback != d.agent_type
def test_confidence_bounds():
    for t in sample_tasks():
        assert 0 < route_task(t).confidence <= 1
def test_sample_routes_cover_all_types():
    assert {d.agent_type for d in route_all(sample_tasks())} == set(AGENT_TYPES)
def test_route_all_empty_rejected():
    with pytest.raises(ValueError): route_all([])
def test_reject_unknown_requested_type():
    with pytest.raises(ValueError): sig(requested_type="swarm")
def test_reject_negative_latency():
    with pytest.raises(ValueError): sig(latency_budget_ms=-1)
def test_absent_signals_rejected():
    with pytest.raises(ValueError): sig(planning_steps=None)
    with pytest.raises(ValueError): sig(collaborators=None)
    with pytest.raises(ValueError): sig(latency_budget_ms=None)
def test_reject_ambiguity_out_of_range():
    with pytest.raises(ValueError): sig(ambiguity=1.5)
def test_agent_type_descriptions_complete():
    assert set(AGENT_TYPES) == {"reactive", "deliberative", "learning", "multi_agent"}
    assert all(AGENT_TYPES.values())
