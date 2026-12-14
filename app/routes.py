"""
routes.py — FastAPI route definitions.

POST /api/ask          — accept a user question, retrieve SOP context, call Granite,
                         return a structured safety response.
GET  /api/sops         — return all SOP sections from the knowledge base.
POST /api/sops         — append a new SOP section and hot-reload the knowledge base.
PUT  /api/sops/{id}    — replace a section by zero-based index and hot-reload.
DELETE /api/sops/{id}  — remove a section by zero-based index and hot-reload.
GET  /api/health       — liveness + demo-mode status.
"""

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.rag import retrieve, get_all_sops, append_sop, update_sop, delete_sop
from app.granite import ask_granite, is_demo_mode

logger = logging.getLogger(__name__)
router = APIRouter()


# ---------------------------------------------------------------------------
# Request / Response models
# ---------------------------------------------------------------------------

class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=1000, description="User safety question")


class SafetyResponse(BaseModel):
    equipment_identified: str
    immediate_safety_alert: str | None
    step_by_step_guidance: list[str]
    clarifying_question: str | None
    sop_references: list[str]
    demo_mode: bool
    retrieved_context_preview: str


class SOPSection(BaseModel):
    heading: str
    body: str


class SOPListResponse(BaseModel):
    total: int
    sections: list[SOPSection]


class AddSOPRequest(BaseModel):
    equipment: str = Field(..., min_length=1, max_length=200, description="Equipment or category name")
    section_title: str = Field(..., min_length=1, max_length=200, description="Section title, e.g. Pre-Use Checklist")
    content: str = Field(..., min_length=1, max_length=8000, description="Markdown content for the section")


class AddSOPResponse(BaseModel):
    heading: str
    total_sections: int
    message: str


class UpdateSOPResponse(BaseModel):
    heading: str
    total_sections: int
    message: str


class DeleteSOPResponse(BaseModel):
    deleted_heading: str
    total_sections: int
    message: str


class HealthResponse(BaseModel):
    status: str
    demo_mode: bool
    message: str


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.get("/health", response_model=HealthResponse, tags=["System"])
def health():
    demo = is_demo_mode()
    return HealthResponse(
        status="ok",
        demo_mode=demo,
        message=(
            "Running in DEMO mode — set IBM_WATSONX_API_KEY and "
            "IBM_WATSONX_PROJECT_ID in .env to enable IBM Granite."
            if demo
            else "Connected to IBM watsonx.ai — IBM Granite is active."
        ),
    )


@router.get("/sops", response_model=SOPListResponse, tags=["Knowledge Base"])
def list_sops():
    """Return all SOP sections from the Markdown knowledge base."""
    sections = get_all_sops()
    return SOPListResponse(
        total=len(sections),
        sections=[SOPSection(**s) for s in sections],
    )


@router.post("/sops", response_model=AddSOPResponse, status_code=201, tags=["Knowledge Base"])
def add_sop(request: AddSOPRequest):
    """
    Append a new SOP section to lab_sops.md and hot-reload the in-memory RAG index.
    The new rule is immediately available for retrieval without restarting the server.
    """
    equipment = request.equipment.strip()
    section_title = request.section_title.strip()
    content = request.content.strip()

    if not equipment or not section_title or not content:
        raise HTTPException(status_code=400, detail="All fields are required.")

    heading = f"{equipment} — {section_title}"
    try:
        append_sop(heading, content)
    except Exception as exc:
        logger.error("Failed to append SOP: %s", exc)
        raise HTTPException(status_code=500, detail=f"Could not save SOP: {exc}")

    sections = get_all_sops()
    return AddSOPResponse(
        heading=heading,
        total_sections=len(sections),
        message=f"Section '{heading}' added successfully. Knowledge base now has {len(sections)} sections.",
    )


@router.put("/sops/{sop_id}", response_model=UpdateSOPResponse, tags=["Knowledge Base"])
def edit_sop(sop_id: int, request: AddSOPRequest):
    """
    Replace the SOP section at zero-based index sop_id.
    Writes atomically and reloads the in-memory RAG index.
    """
    equipment = request.equipment.strip()
    section_title = request.section_title.strip()
    content = request.content.strip()

    if not equipment or not section_title or not content:
        raise HTTPException(status_code=400, detail="All fields are required.")

    new_heading = f"{equipment} — {section_title}"
    try:
        update_sop(sop_id, new_heading, content)
    except IndexError:
        raise HTTPException(status_code=404, detail=f"SOP section {sop_id} not found.")
    except Exception as exc:
        logger.error("Failed to update SOP %d: %s", sop_id, exc)
        raise HTTPException(status_code=500, detail=f"Could not update SOP: {exc}")

    sections = get_all_sops()
    return UpdateSOPResponse(
        heading=new_heading,
        total_sections=len(sections),
        message=f"Section updated to '{new_heading}'. Knowledge base now has {len(sections)} sections.",
    )


@router.delete("/sops/{sop_id}", response_model=DeleteSOPResponse, tags=["Knowledge Base"])
def remove_sop(sop_id: int):
    """
    Delete the SOP section at zero-based index sop_id.
    Writes atomically and reloads the in-memory RAG index.
    """
    try:
        deleted_heading = delete_sop(sop_id)
    except IndexError:
        raise HTTPException(status_code=404, detail=f"SOP section {sop_id} not found.")
    except Exception as exc:
        logger.error("Failed to delete SOP %d: %s", sop_id, exc)
        raise HTTPException(status_code=500, detail=f"Could not delete SOP: {exc}")

    sections = get_all_sops()
    return DeleteSOPResponse(
        deleted_heading=deleted_heading,
        total_sections=len(sections),
        message=f"Section '{deleted_heading}' deleted. Knowledge base now has {len(sections)} sections.",
    )


@router.post("/ask", response_model=SafetyResponse, tags=["Copilot"])
def ask(request: AskRequest):
    """
    Main copilot endpoint.

    1. Retrieves the top-3 most relevant SOP sections for the question.
    2. Passes question + context to IBM Granite (or demo fallback).
    3. Returns a structured safety response.
    """
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question must not be empty.")

    # Step 1 — Retrieve relevant SOP context
    context = retrieve(question, top_n=3)
    logger.info("Question: %r | Context length: %d chars", question, len(context))

    # Step 2 — Call Granite (or demo)
    result = ask_granite(question, context)

    # Step 3 — Validate and coerce the response fields defensively
    def _str_or_none(v) -> str | None:
        return str(v).strip() if v and str(v).strip().lower() not in ("null", "none", "") else None

    def _str_list(v) -> list[str]:
        if isinstance(v, list):
            return [str(i) for i in v if i]
        if isinstance(v, str) and v.strip():
            return [v.strip()]
        return []

    return SafetyResponse(
        equipment_identified=str(result.get("equipment_identified", "Unknown")),
        immediate_safety_alert=_str_or_none(result.get("immediate_safety_alert")),
        step_by_step_guidance=_str_list(result.get("step_by_step_guidance", [])),
        clarifying_question=_str_or_none(result.get("clarifying_question")),
        sop_references=_str_list(result.get("sop_references", [])),
        demo_mode=is_demo_mode(),
        retrieved_context_preview=context[:400] + ("…" if len(context) > 400 else ""),
    )
