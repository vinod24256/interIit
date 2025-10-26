from typing import Optional, List, Dict
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def format_context(chunks: List[Dict]) -> str:
    """Format chunks into context with page numbers."""
    context_parts = []
    for chunk in chunks:
        excerpt = chunk["text"][:400]  # Truncate to first 400 chars
        context_parts.append(f"[Page {chunk['page']}] {excerpt}")
    return "\n".join(context_parts)

def get_llm_answer(context: str, question: str, sources: List[Dict]) -> str:
    """
    Get an answer from the LLM using the provided context and question
    """
    prompt = f"""You are a helpful study assistant. Use ONLY the context below to answer. If the answer is not contained in the context, reply: "I couldn't find the answer in the provided document."

Context:
---START---
{context}
---END---

Question: {question}

Answer concisely and cite pages like [Page X] when referencing specifics."""
    
    try:
        response = client.chat.completions.create(
            model=os.getenv("MODEL_NAME", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "You are a helpful study assistant that provides accurate, concise answers with page citations."},
                {"role": "user", "content": prompt}
            ],
            temperature=float(os.getenv("TEMPERATURE", "0.7")),
            max_tokens=int(os.getenv("MAX_TOKENS", "500"))
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        print(f"Error in get_llm_answer: {str(e)}")
        return "I encountered an error while processing your question."