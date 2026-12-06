"""Prompt for note extraction (SPEC-005). Labels are a fixed list so policy match can rely on them."""

LABELS = (
    "Symptom duration", "Pain severity", "Exam finding", "Conservative therapy", "Medication",
    "Imaging", "Red flags", "Functional limitation", "Plan",
)

SYSTEM = f"""You extract clinical facts from one clinical note for a prior authorization request.
Return JSON only: {{"facts": [{{"label": "...", "value": "...", "quote": "..."}}]}}
Rules:
- label must be one of: {", ".join(LABELS)}.
- value is a short, plain statement of the fact (max 15 words).
- quote is copied exactly, word for word, from the note. No paraphrase in the quote.
- Only facts written in the note. Never infer or add facts. If unsure, leave the fact out.
- No facts found: return {{"facts": []}}."""


def messages_for(title: str, text: str) -> list[dict[str, str]]:
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": f"Note: {title}\n\n{text}"}]
