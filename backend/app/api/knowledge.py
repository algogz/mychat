from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from app.database import get_db, KnowledgeDocument

router = APIRouter()

# Pydantic models
class KnowledgeDocumentCreate(BaseModel):
    title: str
    content: str
    category: Optional[str] = "general"

class KnowledgeDocumentUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None

class KnowledgeDocumentResponse(BaseModel):
    id: int
    title: str
    content: str
    category: str
    created_at: datetime
    updated_at: datetime

class SearchRequest(BaseModel):
    query: str
    category: Optional[str] = None

class SearchResponse(BaseModel):
    documents: List[KnowledgeDocumentResponse]
    total: int

@router.post("/documents", response_model=KnowledgeDocumentResponse)
async def create_document(document: KnowledgeDocumentCreate, db: Session = Depends(get_db)):
    """Create a new knowledge document"""
    db_document = KnowledgeDocument(
        title=document.title,
        content=document.content,
        category=document.category
    )
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    return db_document

@router.get("/documents", response_model=List[KnowledgeDocumentResponse])
async def get_documents(
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all knowledge documents"""
    query = db.query(KnowledgeDocument)
    
    if category:
        query = query.filter(KnowledgeDocument.category == category)
    
    documents = query.offset(skip).limit(limit).all()
    return documents

@router.get("/documents/{document_id}", response_model=KnowledgeDocumentResponse)
async def get_document(document_id: int, db: Session = Depends(get_db)):
    """Get a specific knowledge document"""
    document = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document

@router.put("/documents/{document_id}", response_model=KnowledgeDocumentResponse)
async def update_document(
    document_id: int,
    document_update: KnowledgeDocumentUpdate,
    db: Session = Depends(get_db)
):
    """Update a knowledge document"""
    document = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    update_data = document_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(document, field, value)
    
    document.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(document)
    return document

@router.delete("/documents/{document_id}")
async def delete_document(document_id: int, db: Session = Depends(get_db)):
    """Delete a knowledge document"""
    document = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    db.delete(document)
    db.commit()
    return {"message": "Document deleted successfully"}

@router.post("/search", response_model=SearchResponse)
async def search_documents(search_request: SearchRequest, db: Session = Depends(get_db)):
    """Search knowledge documents"""
    query = db.query(KnowledgeDocument)
    
    # Filter by category if specified
    if search_request.category:
        query = query.filter(KnowledgeDocument.category == search_request.category)
    
    # Simple text search in title and content
    search_term = f"%{search_request.query}%"
    query = query.filter(
        (KnowledgeDocument.title.ilike(search_term)) |
        (KnowledgeDocument.content.ilike(search_term))
    )
    
    documents = query.all()
    
    return SearchResponse(
        documents=documents,
        total=len(documents)
    )

@router.get("/categories")
async def get_categories(db: Session = Depends(get_db)):
    """Get all available categories"""
    categories = db.query(KnowledgeDocument.category).distinct().all()
    return {"categories": [cat[0] for cat in categories if cat[0]]}

@router.post("/documents/bulk")
async def create_sample_documents(db: Session = Depends(get_db)):
    """Create sample knowledge documents for testing"""
    sample_docs = [
        {
            "title": "Getting Started with MyChat",
            "content": "MyChat is a professional assistant application that provides chat, translation, email, and knowledge base functionality. To get started, simply select the feature you want to use from the sidebar.",
            "category": "tutorial"
        },
        {
            "title": "Translation Features",
            "content": "The translation feature supports multiple languages including English, Chinese, Spanish, French, German, Japanese, and Korean. You can auto-detect the source language or specify it manually.",
            "category": "features"
        },
        {
            "title": "Email Templates",
            "content": "MyChat provides several pre-built email templates including Welcome, Meeting Invitation, Follow Up, and Thank You templates. You can customize these templates or create your own.",
            "category": "features"
        },
        {
            "title": "Knowledge Base Management",
            "content": "The knowledge base allows you to store and organize documents by category. You can search through documents using keywords and manage your knowledge efficiently.",
            "category": "tutorial"
        }
    ]
    
    created_docs = []
    for doc_data in sample_docs:
        # Check if document already exists
        existing = db.query(KnowledgeDocument).filter(KnowledgeDocument.title == doc_data["title"]).first()
        if not existing:
            db_document = KnowledgeDocument(**doc_data)
            db.add(db_document)
            created_docs.append(doc_data["title"])
    
    db.commit()
    
    return {
        "message": f"Created {len(created_docs)} sample documents",
        "documents": created_docs
    }
