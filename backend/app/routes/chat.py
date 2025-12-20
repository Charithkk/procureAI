"""API routes for RAG-based chat functionality"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.services.chat_service import get_chat_service
from app.services.vector_store import get_vector_store

router = APIRouter(prefix="/api/chat", tags=["Chat"])

class ChatRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    answer: str
    tenders: list
    sources: int

@router.post("/query", response_model=ChatResponse)
def chat_query(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    Process natural language query and return answer with relevant tenders
    """
    chat_service = get_chat_service()
    
    if not request.question or len(request.question.strip()) == 0:
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    result = chat_service.query(request.question)
    
    return result

@router.get("/suggestions")
def get_suggestions():
    """Get suggested questions for users"""
    chat_service = get_chat_service()
    return {
        "suggestions": chat_service.get_suggested_questions()
    }

@router.get("/stats")
def get_vector_stats():
    """Get vector database statistics"""
    vector_store = get_vector_store()
    
    return {
        "total_embeddings": vector_store.get_count(),
        "status": "ready"
    }
