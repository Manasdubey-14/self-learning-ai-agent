from pathlib import Path
import re
from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.learning_loop import run_learning_loop


app = FastAPI(
    title="Self-Learning AI Agent",
    description="An experience-driven AI agent with memory, tools, evaluation, and learning.",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    user_id: str = "demo_user"


class ChatResponse(BaseModel):
    answer: str
    tool_used: str | None
    tool_input: str | None
    tool_result: dict | None
    evaluation_score: float
    learned_lesson: str | None
    memories_used: str = ""


MAX_UPLOAD_BYTES = 10 * 1024 * 1024
PDF_CONTENT_TYPES = {"application/pdf", "application/x-pdf"}


@app.get("/")
def root():
    return {
        "message": "Self-Learning AI Agent API is running."
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    result = run_learning_loop(
        user_input=request.message,
        user_id=request.user_id
    )

    return {
        "answer": result.get("answer"),
        "tool_used": result.get("action"),
        "tool_input": result.get("tool_input"),
        "tool_result": result.get("tool_result"),
        "evaluation_score": result.get("evaluation", {}).get("score", 0.0),
        "learned_lesson": result.get("lesson"),
        "memories_used": result.get("memories_used", "")
    }


@app.post("/chat/document", response_model=ChatResponse)
async def chat_with_document(
    message: Annotated[str, Form(...)],
    file: Annotated[UploadFile, File(...)],
    user_id: Annotated[str, Form()] = "demo_user",
):
    """Answer a question grounded in a single, request-scoped PDF upload."""
    if not message.strip():
        raise HTTPException(status_code=422, detail="A document question is required.")

    filename = _safe_pdf_filename(file.filename)
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=415, detail="Upload a PDF file with a .pdf extension.")

    if file.content_type and file.content_type.lower() not in PDF_CONTENT_TYPES:
        raise HTTPException(status_code=415, detail="The uploaded file must have a PDF content type.")

    try:
        content = await file.read(MAX_UPLOAD_BYTES + 1)
    finally:
        await file.close()

    if not content:
        raise HTTPException(status_code=422, detail="The uploaded PDF is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="PDF uploads are limited to 10 MB.")
    if b"%PDF-" not in content[:1024]:
        raise HTTPException(status_code=415, detail="The uploaded file is not a valid PDF.")

    result = run_learning_loop(
        user_input=message.strip(),
        user_id=user_id,
        document={"filename": filename, "content": content},
    )

    return {
        "answer": result.get("answer"),
        "tool_used": result.get("action"),
        "tool_input": result.get("tool_input"),
        "tool_result": result.get("tool_result"),
        "evaluation_score": result.get("evaluation", {}).get("score", 0.0),
        "learned_lesson": result.get("lesson"),
        "memories_used": result.get("memories_used", "")
    }


def _safe_pdf_filename(filename: str | None) -> str:
    candidate = Path(filename or "document.pdf").name
    candidate = re.sub(r"[^A-Za-z0-9._ -]", "_", candidate).strip(" .")
    return candidate[:200] or "document.pdf"
