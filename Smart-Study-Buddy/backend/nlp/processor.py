import fitz  # PyMuPDF
import numpy as np
from typing import List, Dict, Tuple, Optional
from sentence_transformers import SentenceTransformer
import os
import logging
import torch

# Configure logging
logger = logging.getLogger(__name__)

# Global variables
model: Optional[SentenceTransformer] = None
EMB_DIM: Optional[int] = None
INDEX = None
DOCS: List[Dict] = []

def initialize_model() -> None:
    """Initialize the embedding model safely"""
    global model, EMB_DIM
    try:
        model = SentenceTransformer('all-MiniLM-L6-v2')
        EMB_DIM = model.get_sentence_embedding_dimension()
        logger.info("Model initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize model: {str(e)}")
        raise

def cleanup() -> None:
    """Cleanup resources"""
    global model, INDEX, DOCS
    try:
        # Clear CUDA cache if using GPU
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        # Clear FAISS index
        if INDEX is not None:
            INDEX.reset()
            INDEX = None
        
        # Clear documents
        DOCS.clear()
        
        # Clear model
        if model is not None:
            del model
            model = None
            
        logger.info("Cleanup completed successfully")
    except Exception as e:
        logger.error(f"Error during cleanup: {str(e)}")

# Initialize model on module load
try:
    initialize_model()
except Exception as e:
    logger.error(f"Failed to initialize on module load: {str(e)}")
    raise

def extract_text_from_pdf(pdf_bytes: bytes) -> List[Dict]:
    """Extract text from PDF pages with proper formatting."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        
        # Clean and normalize text
        text = " ".join(text.split())
        
        if text.strip():  # Only include non-empty pages
            pages.append({
                "page": page_num + 1,
                "text": text
            })
    
    return pages

def chunk_texts(pages: List[Dict], max_words: int = 200, overlap: int = 50) -> List[Dict]:
    """Split pages into overlapping chunks."""
    chunks = []
    chunk_id = 0
    
    for page in pages:
        words = page["text"].split()
        if not words:
            continue
            
        start = 0
        while start < len(words):
            end = min(start + max_words, len(words))
            chunk_text = " ".join(words[start:end])
            
            chunks.append({
                "page": page["page"],
                "chunk_id": chunk_id,
                "text": chunk_text
            })
            
            chunk_id += 1
            start = end - overlap
    
    return chunks

def build_embeddings(texts: List[str]) -> np.ndarray:
    """Create embeddings for a list of texts."""
    embeddings = model.encode(texts, convert_to_numpy=True)
    return embeddings

def extract_and_embed(pdf_bytes: bytes) -> Tuple[List[Dict], np.ndarray]:
    """Process PDF from bytes to chunks and embeddings."""
    # Extract text from PDF
    pages = extract_text_from_pdf(pdf_bytes)
    
    # Create chunks
    chunks = chunk_texts(pages)
    
    # Create embeddings
    chunk_texts = [chunk["text"] for chunk in chunks]
    embeddings = build_embeddings(chunk_texts)
    
    return chunks, embeddings

def embed_query(query: str) -> np.ndarray:
    """Create embedding for a query string."""
    return model.encode([query], convert_to_numpy=True)