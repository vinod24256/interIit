from fastapi import APIRouter, UploadFile, HTTPException
from nlp.processor import extract_and_embed, INDEX, DOCS
import faiss
import numpy as np

router = APIRouter()

@router.post("/upload_pdf")
async def upload_pdf(file: UploadFile):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    try:
        content = await file.read()
        
        # Process PDF and create embeddings
        global INDEX, DOCS
        docs, embeddings = extract_and_embed(content)
        
        # Create FAISS index
        dimension = embeddings.shape[1]
        INDEX = faiss.IndexFlatL2(dimension)
        INDEX.add(embeddings)
        DOCS = docs
        
        return {
            "message": "PDF processed successfully",
            "pages": max(doc["page"] for doc in docs),
            "chunks": len(docs)
        }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))