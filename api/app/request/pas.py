"""Da Vinci PAS style Claim bundle (FHIR R4) for a prior auth request (SPEC-008). Pure."""

import re
from typing import Any

from app.request.context import RequestContext

CPT = "http://www.ama-assn.org/go/cpt"
ICD10 = "http://hl7.org/fhir/sid/icd-10-cm"
CLAIM_TYPE = "http://terminology.hl7.org/CodeSystem/claim-type"


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def build_bundle(ctx: RequestContext) -> dict[str, Any]:
    pid, org, prac = f"patient-{ctx.patient_id}", f"org-{_slug(ctx.payer)}", "practitioner-requester"
    claim = {
        "resourceType": "Claim",
        "id": f"claim-{ctx.case_id}",
        "status": "active",
        "type": {"coding": [{"system": CLAIM_TYPE, "code": "professional"}]},
        "use": "preauthorization",
        "patient": {"reference": f"Patient/{pid}"},
        "created": ctx.created,
        "insurer": {"reference": f"Organization/{org}"},
        "provider": {"reference": f"Practitioner/{prac}"},
        "priority": {"coding": [{"code": "normal"}]},
        "insurance": [{"sequence": 1, "focal": True,
                       "coverage": {"display": f"{ctx.payer} member {ctx.member_id or 'unknown'}"}}],
        "diagnosis": [
            {"sequence": i, "diagnosisCodeableConcept": {"coding": [{"system": ICD10, "code": code}]}}
            for i, code in enumerate(ctx.icd10, 1)
        ],
        "supportingInfo": [
            {"sequence": i, "category": {"text": s.evidence_label},
             "valueString": f"{s.criterion} Evidence: {s.quote or s.evidence_value}",
             "valueReference": {"reference": s.source_ref.split(":", 1)[-1]}}
            for i, s in enumerate(ctx.supports, 1)
        ],
        "item": [{
            "sequence": 1,
            "productOrService": {"coding": [{"system": CPT, "code": ctx.cpt, "display": ctx.service}]},
            "diagnosisSequence": list(range(1, len(ctx.icd10) + 1)),
            "informationSequence": list(range(1, len(ctx.supports) + 1)),
        }],
    }
    patient = {"resourceType": "Patient", "id": pid, "name": [{"text": ctx.patient_name}],
               "birthDate": ctx.birth_date, "gender": ctx.gender}
    insurer = {"resourceType": "Organization", "id": org, "name": ctx.payer}
    practitioner = {"resourceType": "Practitioner", "id": prac, "name": [{"text": ctx.requester or "Unknown"}]}
    return {
        "resourceType": "Bundle",
        "type": "collection",
        "identifier": {"system": "urn:preclear:request", "value": ctx.case_id},
        "timestamp": ctx.created,
        "entry": [{"fullUrl": f"urn:uuid:{r['id']}", "resource": r} for r in (claim, patient, insurer, practitioner)],
    }
