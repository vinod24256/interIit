# Smart Study Buddy

A smart study assistant that helps you understand and learn from your study materials using AI.

## Features

- PDF document upload and processing
- Natural language question answering
- Context-aware responses
- User-friendly interface
- Real-time interaction

## Tech Stack

### Backend

- FastAPI (Python web framework)
- OpenAI GPT (Language model)
- LangChain (Document processing)
- FAISS (Vector similarity search)
- PyPDF2 (PDF processing)

### Frontend

- HTML/CSS/JavaScript
- Responsive design
- Drag-and-drop file upload

## Setup

1. Clone the repository:

```bash
git clone https://github.com/yourusername/smart-study-buddy.git
cd smart-study-buddy
```

2. Set up the backend:

```bash
cd backend
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
# Install dependencies
pip install -r requirements.txt
```

3. Configure environment variables:

- Copy `.env.example` to `.env`
- Add your OpenAI API key and other configurations

4. Start the backend server:

```bash
python main.py
```

5. Serve the frontend:

- Open the `frontend/index.html` file in a web browser
- Or serve using a local server:

```bash
# Using Python
cd frontend
python -m http.server 3000
```

## Usage

1. Open the web interface in your browser
2. Upload a PDF document
3. Wait for processing to complete
4. Start asking questions about the content
5. Receive AI-powered responses based on the document context

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
