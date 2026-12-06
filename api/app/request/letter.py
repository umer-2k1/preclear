"""Letter of medical necessity from met criteria only (SPEC-008)."""

import json

from app.request.context import RequestContext

SYSTEM = """You write a short letter of medical necessity for a prior authorization request.
Use only the facts given. Do not add symptoms, dates, results or history that are not in the input.
120 to 200 words. Plain text, no markdown. Address it "To the utilization review team at <payer>".
End with the requesting clinician's name. Mention the CPT code and the ICD-10 codes."""


def messages_for(ctx: RequestContext) -> list[dict[str, str]]:
    body = {
        "payer": ctx.payer, "patient": ctx.patient_name, "service": ctx.service, "cpt": ctx.cpt,
        "icd10": ctx.icd10, "requester": ctx.requester,
        "criteria_met": [{"criterion": s.criterion, "evidence": s.quote or s.evidence_value} for s in ctx.supports],
    }
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": json.dumps(body)}]
