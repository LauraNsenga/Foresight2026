"""
main.py — The entry point for our FastAPI backend.

💡 LEARNING NOTE — What is FastAPI?
FastAPI is a modern Python web framework. When you run this file, it starts
an HTTP server that listens for requests from our React frontend.
It auto-generates interactive API docs at http://localhost:8000/docs — open
that in your browser while developing, it's incredibly useful.

💡 LEARNING NOTE — What is async/await?
FastAPI is async by default. This means it can handle multiple requests at
the same time without blocking. Think of it like a restaurant: a waiter
doesn't stand at your table waiting for the kitchen — they take other orders
while your food is being prepared.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from routers import image, symptoms

# Load environment variables from .env file
load_dotenv()

# Create the FastAPI app instance
app = FastAPI(
    title="Women's Cancer Detection API",
    description="AI-powered cancer risk detection using medical images and symptom analysis",
    version="1.0.0"
)

# 💡 LEARNING NOTE — What is CORS?
# CORS (Cross-Origin Resource Sharing) is a browser security feature.
# By default, browsers block requests from one origin (localhost:5173 = React)
# to another (localhost:8000 = FastAPI). We need to explicitly allow it.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],    # Allow GET, POST, PUT, DELETE etc.
    allow_headers=["*"],
)

# Register our routers (groups of related endpoints)
# 💡 LEARNING NOTE — Routers let us split endpoints into separate files
# instead of cramming everything into main.py. Keeps code organized.
app.include_router(image.router, prefix="/api/image", tags=["Image Analysis"])
app.include_router(symptoms.router, prefix="/api/symptoms", tags=["Symptom Analysis"])


@app.get("/")
async def health_check():
    """Simple health check — lets you confirm the server is running."""
    return {"status": "ok", "message": "Women's Cancer Detection API is running"}
