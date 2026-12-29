from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ChatRequest, ChatResponse, ChatSource
from app.services.rag import answer_question

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/ask", response_model=ChatResponse)
def ask_question(payload: ChatRequest, db: Session = Depends(get_db)):
    """Answer a question using the knowledge base (RAG) via Groq."""
    result = answer_question(db, payload.question, crop=payload.crop, top_k=payload.top_k)

    sources = [
        ChatSource(
            document_id=chunk.document_id,
            document_title=chunk.document_title,
            page_number=chunk.page_number,
            score=chunk.score,
            excerpt=chunk.text[:300],
        )
        for chunk in result["sources"]
    ]

    return ChatResponse(answer=result["answer"], sources=sources)