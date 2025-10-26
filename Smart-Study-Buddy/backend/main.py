from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import signal
import sys
from typing import Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="Smart Study Buddy API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Restrict to localhost for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def cleanup_resources() -> None:
    """Cleanup resources before shutdown"""
    try:
        # Clean up FAISS index if it exists
        from nlp.processor import cleanup
        cleanup()
        logger.info("Resources cleaned up successfully")
    except Exception as e:
        logger.error(f"Error during cleanup: {str(e)}")

def signal_handler(sig: Any, frame: Any) -> None:
    """Handle termination signals"""
    logger.info("Received termination signal")
    cleanup_resources()
    sys.exit(0)

# Register signal handlers
signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

# Import routes
try:
    from routes import pdf_routes, query_routes
    
    # Include routers
    app.include_router(pdf_routes.router)
    app.include_router(query_routes.router)
    
except ImportError as e:
    logger.error(f"Failed to import routes: {str(e)}")
    sys.exit(1)

@app.on_event("shutdown")
async def shutdown_event() -> None:
    """Handle application shutdown"""
    cleanup_resources()

if __name__ == "__main__":
    try:
        logger.info("Starting Smart Study Buddy API")
        uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
    except Exception as e:
        logger.error(f"Failed to start server: {str(e)}")
        cleanup_resources()
        sys.exit(1)