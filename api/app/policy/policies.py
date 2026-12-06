"""Demo medical policies for the fictional payers (SPEC-007, D-020). Not real payer policies."""

from dataclasses import dataclass

from app.coverage.eligibility import payer_key


@dataclass(frozen=True)
class Criterion:
    id: str
    text: str


@dataclass(frozen=True)
class Policy:
    id: str
    title: str
    criteria: tuple[Criterion, ...]


_RADICULAR_INJECTION = (
    Criterion("radicular_pain", "Radicular pain is documented (pain radiating along a nerve root distribution)."),
    Criterion("imaging_root", "Imaging shows a finding that contacts or compresses the affected nerve root."),
    Criterion("level_specified", "The planned injection level and approach are specified."),
)

POLICIES: dict[tuple[str, str], Policy] = {
    ("Northwind Health", "72148"): Policy("NWH-IMG-014", "MRI of the lumbar spine", (
        Criterion("radiculopathy", "Low back pain with radiculopathy or a neurological deficit is documented."),
        Criterion("conservative_6w", "At least 6 weeks of conservative therapy (physical therapy, medication) were completed without relief."),
        Criterion("neuro_exam", "A neurological examination is documented (strength, reflexes, or straight leg raise)."),
        Criterion("red_flags", "Red flags were assessed (for example saddle anesthesia, bowel or bladder symptoms)."),
    )),
    ("Northwind Health", "97110"): Policy("NWH-PT-022", "Outpatient physical therapy", (
        Criterion("diagnosis", "The diagnosis supports physical therapy (musculoskeletal pain or dysfunction)."),
        Criterion("pt_evaluation", "A physical therapy initial evaluation with measurable functional goals is in the record."),
        Criterion("visits_12", "The request is for 12 visits or fewer."),
    )),
    ("Northwind Health", "62323"): Policy("NWH-PAIN-007", "Lumbar epidural steroid injection", _RADICULAR_INJECTION),
    ("Summit Choice", "73721"): Policy("SCH-MSK-009", "MRI of the knee", (
        Criterion("mechanical", "Mechanical symptoms (locking, catching) or a positive meniscal test (for example McMurray) are documented."),
        Criterion("conservative_6w", "At least 6 weeks of conservative therapy (exercise, NSAIDs) were completed without relief."),
        Criterion("xray", "A weight-bearing X-ray of the knee was done."),
    )),
    ("Lakeshore HMO", "74160"): Policy("LKS-IMG-031", "CT of the abdomen with contrast", (
        Criterion("pain_features", "Abdominal pain for 2 weeks or more, or with fever or weight loss, is documented."),
        Criterion("prior_workup", "Prior imaging or lab work was done and did not give a diagnosis."),
    )),
    ("Lakeshore HMO", "62323"): Policy("LKS-PAIN-012", "Lumbar epidural steroid injection", _RADICULAR_INJECTION),
}


def policy_for(payer: str | None, cpt: str) -> Policy | None:
    key = payer_key(payer)
    return POLICIES.get((key, cpt)) if key else None
