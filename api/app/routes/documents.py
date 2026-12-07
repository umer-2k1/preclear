from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.followup.documents import DocumentError, add_document
from app.workflow.stream import start_run

router = APIRouter(prefix="/api", tags=["documents"])


class DocumentIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=20, max_length=20000)
    added_by: str = Field(default="Sara Khan", max_length=120)


@router.post("/cases/{case_id}/documents")
async def post_document(case_id: str, body: DocumentIn) -> dict:
    """Add an outside record (text). The extract model reads it with the quote check (SPEC-010)."""
    try:
        out = await add_document(case_id, body.title, body.text, body.added_by)
    except DocumentError as e:
        raise HTTPException(409, str(e)) from e
    # The record closed the gap: the agents continue by themselves (SPEC-015).
    out["agents_started"] = bool(out.get("moved_to")) and start_run(case_id)
    return out
