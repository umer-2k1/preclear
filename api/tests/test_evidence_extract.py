import pytest

from app.evidence.extract import grounded_facts, parse_facts
from app.evidence.notes import Note

NOTE = Note("hapi:DocumentReference/n1", "Consult", None,
            "Pain 7/10, worse with sitting. Completed 4 weeks of physical therapy so far.")


def test_parse_facts_strips_code_fence():
    assert parse_facts('```json\n{"facts": [{"label": "Pain severity"}]}\n```') == [{"label": "Pain severity"}]


def test_parse_facts_accepts_bare_list():
    assert parse_facts('[{"label": "Plan"}]') == [{"label": "Plan"}]


def test_parse_facts_bad_json_raises():
    with pytest.raises(ValueError):
        parse_facts("sorry, I cannot help")


def test_grounded_facts_drops_made_up_quotes_and_labels():
    r = grounded_facts(NOTE, [
        {"label": "Pain severity", "value": "Pain 7/10", "quote": "Pain 7/10"},
        {"label": "Conservative therapy", "value": "6 weeks PT", "quote": "Completed 6 weeks of physical therapy"},
        {"label": "Billing", "value": "x", "quote": "worse with sitting"},
    ])
    assert [(f.label, f.source_type, f.source_ref) for f in r.facts] == [
        ("Pain severity", "document", "hapi:DocumentReference/n1")]
    assert r.dropped == 2
