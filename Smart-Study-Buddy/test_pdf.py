from backend.nlp.processor import extract_text_from_pdf, chunk_texts
import fitz

# Test PDF extraction
doc = fitz.open('sample_data/test.pdf')
pdf_bytes = doc.tobytes()
doc.close()

pages = extract_text_from_pdf(pdf_bytes)
print('Pages extracted:', len(pages))
for page in pages:
    print('Page', page['page'], ':', page['text'][:100])

chunks = chunk_texts(pages)
print('Chunks created:', len(chunks))
for chunk in chunks:
    print('Chunk', chunk['chunk_id'], 'Page', chunk['page'], ':', chunk['text'][:100])
