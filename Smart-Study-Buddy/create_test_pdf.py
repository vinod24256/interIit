import fitz

def create_test_pdf():
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 50), 'Smart Study Buddy Test Document')
    page.insert_text((50, 100), 'This is a test PDF for the Smart Study Buddy application.')
    page.insert_text((50, 150), 'It demonstrates PDF processing and question answering capabilities.')
    page.insert_text((50, 200), 'The system uses AI to provide intelligent responses based on document content.')
    page.insert_text((50, 250), 'Key features include natural language processing, vector embeddings, and conversational AI.')
    doc.save('sample_data/test.pdf')
    print('Test PDF created successfully')

if __name__ == "__main__":
    create_test_pdf()
