from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from api_models import RawThought, CaptureRequest
from database import get_db, init_db
from service import RawThoughtService

app = FastAPI(
    title="Trunq API",
    description="Capture and store your thoughts",
    version="1.0.0"
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Modify this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Welcome to Trunq API!"}


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post("/api/v1/capture", response_model=RawThought)
async def capture_thought(
    request: CaptureRequest,
    db: Session = Depends(get_db)
):
    """
    Capture a new thought.
    Creates an immutable RawThought and stores it in the database.
    """
    service = RawThoughtService(db)
    return service.capture_thought(request)


@app.get("/api/v1/thoughts", response_model=List[RawThought])
async def list_thoughts(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List all thoughts with pagination.
    """
    service = RawThoughtService(db)
    return service.list_thoughts(skip=skip, limit=limit)


@app.get("/api/v1/thoughts/{thought_id}", response_model=RawThought)
async def get_thought(
    thought_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific thought by ID.
    """
    service = RawThoughtService(db)
    thought = service.get_thought(thought_id)
    if not thought:
        raise HTTPException(status_code=404, detail="Thought not found")
    return thought


@app.get("/api/v1/thoughts/source/{source}", response_model=List[RawThought])
async def list_thoughts_by_source(
    source: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List thoughts by source with pagination.
    """
    service = RawThoughtService(db)
    return service.list_thoughts_by_source(source=source, skip=skip, limit=limit)


@app.delete("/api/v1/thoughts/{thought_id}")
async def delete_thought(
    thought_id: str,
    db: Session = Depends(get_db)
):
    """
    Delete a thought by ID.
    """
    service = RawThoughtService(db)
    deleted = service.delete_thought(thought_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Thought not found")
    return {"message": "Thought deleted successfully"}


@app.get("/api/v1/stats")
async def get_stats(db: Session = Depends(get_db)):
    """
    Get statistics about thoughts.
    """
    service = RawThoughtService(db)
    return service.get_stats()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
