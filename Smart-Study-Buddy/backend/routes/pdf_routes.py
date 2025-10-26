from fastapi import APIRouter, UploadFile, HTTPException, Header
from nlp.processor import extract_and_embed, get_session_data, set_session_data
import faiss
import numpy as np
import uuid

router = APIRouter()

@router.post("/upload_pdf")
async def upload_pdf(file: UploadFile, x_session_id: str = Header(None, alias="X-Session-ID")):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    # Generate session ID if not provided
    if not x_session_id:
        x_session_id = str(uuid.uuid4())

    try:
        content = await file.read()

        # Process PDF and create embeddings
        docs, embeddings = extract_and_embed(content)

        if len(docs) == 0:
            raise HTTPException(status_code=400, detail="No text content found in PDF")

        # Create FAISS index for this session
        dimension = embeddings.shape[1]
        index = faiss.IndexFlatL2(dimension)
        index.add(embeddings)

        # Store session data
        set_session_data(x_session_id, index, docs)

        return {
            "message": "PDF processed successfully",
            "session_id": x_session_id,
            "pages": max(doc["page"] for doc in docs) if docs else 0,
            "chunks": len(docs)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")
