from fastapi import APIRouter, Body, HTTPException
from services.llm_service import get_llm_answer, format_context
from nlp.processor import INDEX, DOCS, embed_query
import numpy as np
import faiss

router = APIRouter()

@router.post("/ask")
async def ask_question(
    question: str = Body(..., embed=True),
    context_size: int = Body(3, embed=True)
):
    try:
        if INDEX is None or not DOCS:
            raise HTTPException(status_code=400, detail="No PDF has been uploaded yet")
            
        # Get query embedding and search
        q_emb = embed_query(question)
        D, I = INDEX.search(q_emb, k=context_size)
        
        # Get top chunks and their metadata
        sources = []
        relevant_chunks = []
        
        for score, idx in zip(D[0], I[0]):
            chunk = DOCS[idx]
            relevant_chunks.append(chunk)
            sources.append({
                "page": chunk["page"],
                "excerpt": chunk["text"][:200] + "...",  # Truncated preview
                "score": float(score)
            })
        
        # Format context for LLM
        context = format_context(relevant_chunks)
        
        # Get LLM answer
        answer = get_llm_answer(context, question, sources)
        
        return {
            "answer": answer,
            "sources": sources
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))