from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from app.models.api_models import RawThought, CaptureRequest, ThoughtAnalysis, IntentType
from app.core.database import get_db, init_db, SessionLocal
from app.services.thought_service import RawThoughtService, ThoughtAnalysisService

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


def analyze_thought_background(thought_id: str):
    """
    Background task to analyze a thought.
    Runs after the response is sent to the user.
    """
    db = SessionLocal()
    try:
        service = ThoughtAnalysisService(db)
        service.analyze_thought(thought_id)
        print(f"✓ Background analysis completed for thought: {thought_id}")
    except Exception as e:
        print(f"✗ Background analysis failed for {thought_id}: {e}")
    finally:
        db.close()


@app.post("/api/v1/capture", response_model=RawThought)
async def capture_thought(
    request: CaptureRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Capture a new thought with AI-powered entity extraction.

    - Extracts entities (people, projects, dates, etc.) using AI
    - Returns the thought immediately with extracted data
    - Analysis happens automatically in the background
    """
    # Capture the thought with extraction (fast, returns immediately)
    thought_service = RawThoughtService(db)
    thought = thought_service.capture_thought(request)

    # Queue background analysis (runs after response is sent)
    background_tasks.add_task(analyze_thought_background, thought.id)

    return thought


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


# ===== Analysis Endpoints =====

@app.post("/api/v1/thoughts/{thought_id}/analyze", response_model=ThoughtAnalysis)
async def analyze_thought(
    thought_id: str,
    db: Session = Depends(get_db)
):
    """
    Analyze a thought to extract intent and structured data.
    Creates a new analysis version for the thought.
    """
    service = ThoughtAnalysisService(db)
    analysis = service.analyze_thought(thought_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Thought not found")
    return analysis


@app.get("/api/v1/analyses", response_model=List[ThoughtAnalysis])
async def list_analyses(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List all analyses with pagination.
    """
    service = ThoughtAnalysisService(db)
    return service.list_analyses(skip=skip, limit=limit)


@app.get("/api/v1/analyses/{analysis_id}", response_model=ThoughtAnalysis)
async def get_analysis(
    analysis_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific analysis by ID.
    """
    service = ThoughtAnalysisService(db)
    analysis = service.get_analysis(analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis


@app.get("/api/v1/thoughts/{thought_id}/analysis", response_model=ThoughtAnalysis)
async def get_thought_analysis(
    thought_id: str,
    db: Session = Depends(get_db)
):
    """
    Get the latest analysis for a specific thought.
    """
    service = ThoughtAnalysisService(db)
    analysis = service.get_analysis_for_thought(thought_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="No analysis found for this thought")
    return analysis


@app.get("/api/v1/thoughts/{thought_id}/analyses", response_model=List[ThoughtAnalysis])
async def get_all_thought_analyses(
    thought_id: str,
    db: Session = Depends(get_db)
):
    """
    Get all analysis versions for a specific thought.
    """
    service = ThoughtAnalysisService(db)
    return service.get_all_analyses_for_thought(thought_id)


@app.get("/api/v1/analyses/intent/{intent_type}", response_model=List[ThoughtAnalysis])
async def list_analyses_by_intent(
    intent_type: IntentType,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List analyses by intent type with pagination.
    """
    service = ThoughtAnalysisService(db)
    return service.list_analyses_by_intent(intent_type=intent_type, skip=skip, limit=limit)


@app.delete("/api/v1/analyses/{analysis_id}")
async def delete_analysis(
    analysis_id: str,
    db: Session = Depends(get_db)
):
    """
    Delete an analysis by ID.
    """
    service = ThoughtAnalysisService(db)
    deleted = service.delete_analysis(analysis_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return {"message": "Analysis deleted successfully"}


@app.get("/api/v1/analyses/stats")
async def get_analysis_stats(db: Session = Depends(get_db)):
    """
    Get statistics about analyses.
    """
    service = ThoughtAnalysisService(db)
    return service.get_stats()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
