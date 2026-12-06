import base64

from app.evidence.notes import quote_found, read_notes


def _doc(id_, text, ctype="text/plain", date="2026-10-02T10:00:00Z"):
    data = base64.b64encode(text.encode()).decode()
    return {"id": id_, "date": date, "type": {"text": "Consult"},
            "content": [{"attachment": {"contentType": ctype, "data": data}}]}


def test_read_notes_decodes_text_and_sorts_by_date():
    notes = read_notes("hapi", [_doc("b", "Later note"), _doc("a", "Early note", date="2026-08-20T10:00:00Z")])
    assert [(n.ref, n.text) for n in notes] == [("hapi:DocumentReference/a", "Early note"),
                                               ("hapi:DocumentReference/b", "Later note")]
    assert notes[0].title == "Consult"


def test_read_notes_skips_pdf():
    assert read_notes("hapi", [_doc("p", "%PDF", ctype="application/pdf")]) == []


def test_quote_found_ignores_case_and_spacing():
    text = "Completed 4 weeks of physical\n therapy so far with no lasting relief."
    assert quote_found("completed 4 weeks of physical therapy", text)


def test_quote_not_in_note_is_rejected():
    assert not quote_found("Completed 6 weeks of physical therapy", "Completed 4 weeks of physical therapy")
    assert not quote_found("", "anything")
    assert not quote_found(None, "anything")
