"""Readable X12 278 request view of the same request (SPEC-008). A view, not an EDI file."""

from typing import Any

from app.request.context import RequestContext


def build_278(ctx: RequestContext) -> dict[str, Any]:
    return {
        "transaction": "278 Health Care Services Review - Request",
        "BHT": {"purpose": "13 Request", "reference": ctx.case_id, "date": ctx.created},
        "UM": {"request_category": "HS Health Services Review", "certification_type": "I Initial",
               "service_type": "73 Diagnostic Medical" if ctx.cpt.startswith("7") else "1 Medical Care"},
        "payer": ctx.payer,
        "requester": ctx.requester,
        "subscriber": {"name": ctx.patient_name, "member_id": ctx.member_id, "birth_date": ctx.birth_date},
        "diagnoses": [{"qualifier": "ABK" if i == 0 else "ABF", "code": c} for i, c in enumerate(ctx.icd10)],
        "service": {"procedure_qualifier": "HC", "code": ctx.cpt, "description": ctx.service, "quantity": 1},
        "attachments": len(ctx.supports),
    }
