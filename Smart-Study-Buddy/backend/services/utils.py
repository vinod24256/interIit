import re
import os
from typing import Optional

def clean_file_name(filename: str) -> str:
    """
    Clean and sanitize filename
    """
    # Remove invalid characters
    clean_name = re.sub(r'[<>:"/\\|?*]', '', filename)
    # Replace spaces with underscores
    clean_name = clean_name.replace(' ', '_')
    return clean_name

def ensure_directory(directory: str) -> None:
    """
    Ensure a directory exists, create if it doesn't
    """
    if not os.path.exists(directory):
        os.makedirs(directory)

def safe_split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """
    Split text into chunks with overlap, trying to break at sentence boundaries
    """
    # Split into sentences first (simple approach)
    sentences = re.split(r'(?<=[.!?])\s+', text)
    chunks = []
    current_chunk = []
    current_size = 0
    
    for sentence in sentences:
        sentence_size = len(sentence)
        
        if current_size + sentence_size > chunk_size and current_chunk:
            # Store the chunk
            chunks.append(' '.join(current_chunk))
            # Keep last sentences for overlap
            overlap_size = 0
            overlap_chunk = []
            for s in reversed(current_chunk):
                if overlap_size + len(s) <= overlap:
                    overlap_chunk.insert(0, s)
                    overlap_size += len(s)
                else:
                    break
            current_chunk = overlap_chunk
            current_size = overlap_size
        
        current_chunk.append(sentence)
        current_size += sentence_size
    
    # Don't forget the last chunk
    if current_chunk:
        chunks.append(' '.join(current_chunk))
    
    return chunks