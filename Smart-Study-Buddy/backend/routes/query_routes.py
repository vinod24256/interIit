from fastapi import APIRouter, Body, HTTPException, Header
from services.llm_service import get_llm_answer, format_context
from nlp.processor import get_session_data, embed_query
import numpy as np
import faiss

router = APIRouter()

@router.post("/ask")
async def ask_question(
    question: str = Body(..., embed=True),
    context_size: int = Body(3, embed=True),
    x_session_id: str = Header(..., alias="X-Session-ID")
):
    try:
        # Validate session
        if not x_session_id:
            raise HTTPException(status_code=400, detail="Session ID is required")

        session_data = get_session_data(x_session_id)
        index = session_data.get('index')
        docs = session_data.get('docs', [])

        if index is None or not docs:
            raise HTTPException(status_code=400, detail="No PDF has been uploaded for this session. Please upload a PDF first.")

        # Validate question
        if not question or not question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")

        # Get query embedding and search
        q_emb = embed_query(question.strip())
        D, I = index.search(q_emb, k=min(context_size, len(docs)))

        # Get top chunks and their metadata
        sources = []
        relevant_chunks = []

        for score, idx in zip(D[0], I[0]):
            if idx < len(docs):
                chunk = docs[idx]
                relevant_chunks.append(chunk)
                sources.append({
                    "page": chunk["page"],
                    "excerpt": chunk["text"][:200] + "..." if len(chunk["text"]) > 200 else chunk["text"],
                    "score": float(score)
                })

        if not relevant_chunks:
            raise HTTPException(status_code=404, detail="No relevant content found in the document")

        # Format context for LLM
        context = format_context(relevant_chunks)

        # Get LLM answer
        answer = get_llm_answer(context, question.strip(), sources)

        return {
            "answer": answer,
            "sources": sources
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")
