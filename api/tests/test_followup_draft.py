from app.followup.draft import parse_draft


def test_addressed_draft_keeps_valid_ids():
    d = parse_draft('{"addressed": true, "evidence_ids": [3, 9], "letter": "Dear payer", "explanation": "X-ray found"}', {3})
    assert d.addressed and d.evidence_ids == [3] and d.letter == "Dear payer"


def test_addressed_without_valid_ids_is_not_addressed():
    d = parse_draft('{"addressed": true, "evidence_ids": [99], "letter": "Dear payer"}', {3})
    assert not d.addressed and d.letter == ""


def test_not_addressed_drops_letter():
    d = parse_draft('```json\n{"addressed": false, "evidence_ids": [], "letter": "x", "explanation": "No PT"}\n```', {1})
    assert not d.addressed and d.letter == "" and d.explanation == "No PT"
