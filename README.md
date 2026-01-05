# Trunq Backend

A FastAPI-based thought capture and analysis system with a clean layered architecture.

## Features

- **Thought Capture**: Fast capture from multiple sources (keyboard, mobile, device)
- **AI-Powered Extraction**: Automatically extract people, projects, dates, actions, URLs using OpenAI GPT-3.5-turbo
- **AI-Powered Analysis**: Automatic background intent detection (TASK, IDEA, NOTE, QUESTION) with structured data extraction
- **Background Processing**: Non-blocking analysis using FastAPI BackgroundTasks
- **Layered Architecture**: API → Service → Repository → Database
- **SQLite Storage**: Local database with SQLAlchemy ORM
- **RESTful API**: Full CRUD operations with pagination
- **Auto Documentation**: Swagger UI and ReDoc
- **CORS Enabled**: Ready for frontend integration

## Requirements

- Python 3.8+
- OpenAI API Key (get one at https://platform.openai.com/api-keys)

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
```

2. Activate the virtual environment:
```bash
# On macOS/Linux
source venv/bin/activate

# On Windows
venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-proj-your-api-key-here
```

## Running the Application

Start the development server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## Testing AI Analysis

Test the AI-powered analysis with the provided test script:
```bash
python -m tests.test_analysis
```

This will demonstrate how the system analyzes different types of thoughts:
- **Tasks**: Action items, todos, reminders
- **Ideas**: Creative thoughts, suggestions, potential projects
- **Questions**: Things to research, uncertainties
- **Notes**: Information, observations, references

The test shows the detected intent and extracted structured data for each thought type.

## API Documentation

Once the server is running, you can access:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Available Endpoints

### Core Endpoints
- `GET /` - Root endpoint
- `GET /health` - Health check

### Thought Endpoints
- `POST /api/v1/capture` - Capture a new thought
- `GET /api/v1/thoughts` - List all thoughts (paginated)
- `GET /api/v1/thoughts/{id}` - Get specific thought by ID
- `GET /api/v1/thoughts/source/{source}` - List thoughts by source
- `DELETE /api/v1/thoughts/{id}` - Delete a thought
- `GET /api/v1/stats` - Get thought statistics

### Analysis Endpoints
- `POST /api/v1/thoughts/{id}/analyze` - Analyze a thought
- `GET /api/v1/analyses` - List all analyses (paginated)
- `GET /api/v1/analyses/{id}` - Get specific analysis by ID
- `GET /api/v1/thoughts/{id}/analysis` - Get latest analysis for a thought
- `GET /api/v1/thoughts/{id}/analyses` - Get all analysis versions for a thought
- `GET /api/v1/analyses/intent/{type}` - List analyses by intent type (TASK/IDEA/NOTE/QUESTION)
- `DELETE /api/v1/analyses/{id}` - Delete an analysis
- `GET /api/v1/analyses/stats` - Get analysis statistics

## Project Structure

```
backend/
├── app/                           # Main application package
│   ├── __init__.py
│   ├── main.py                    # FastAPI app entry point
│   ├── models/                    # Data models
│   │   ├── __init__.py
│   │   ├── api_models.py          # Pydantic models (API layer)
│   │   └── db_models.py           # SQLAlchemy models (DB layer)
│   ├── services/                  # Business logic
│   │   ├── __init__.py
│   │   ├── thought_service.py     # Thought capture and management
│   │   ├── extraction_service.py  # AI entity extraction
│   │   └── analysis_service.py    # AI intent detection
│   ├── repositories/              # Data access layer
│   │   ├── __init__.py
│   │   └── repository.py          # Database operations
│   ├── core/                      # Core infrastructure
│   │   ├── __init__.py
│   │   └── database.py            # DB connection and session
│   └── api/                       # API routes (future: split endpoints)
│       └── routes/
├── tests/                         # Test files
│   ├── __init__.py
│   └── test_analysis.py
├── scripts/                       # Utility scripts
│   ├── __init__.py
│   └── recreate_tables.py
├── docs/                          # Documentation
│   ├── ROADMAP.md
│   ├── NEXT_STEPS.md
│   ├── SETUP_EXTRACTION.md
│   ├── EXTRACTION_VS_ANALYSIS.md
│   └── BACKGROUND_ANALYSIS.md
├── data/                          # Database files (gitignored)
│   └── trunq.db
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Architecture

The project follows a clean **4-layer architecture**:

1. **API Layer** (`app/main.py`) - HTTP endpoints, request/response handling
2. **Service Layer** (`app/services/`) - Business logic, orchestration
3. **Repository Layer** (`app/repositories/`) - Database queries, data access
4. **Storage Layer** (`app/core/database.py`, `app/models/db_models.py`) - Database schema and connections

## Example Usage

### Capture a Thought with AI Extraction
```bash
curl -X POST "http://localhost:8000/api/v1/capture" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Need to talk to Sarah about pricing strategy by Friday. Check competitor.com",
    "source": "keyboard"
  }'
```

**Response:**
```json
{
  "id": "abc-123",
  "content": "Need to talk to Sarah about pricing strategy by Friday. Check competitor.com",
  "source": "keyboard",
  "created_at": "2025-01-03T10:00:00Z",
  "extracted": {
    "people": ["Sarah"],
    "projects": ["pricing strategy"],
    "dates": ["2025-01-10"],
    "actions": ["talk to Sarah", "check competitor.com"],
    "urls": ["competitor.com"],
    "keywords": ["pricing", "strategy"],
    "sentiment": "neutral"
  }
}
```

**What you get:**
- **Immediate Response**: The thought with extracted entities (people, projects, dates, actions, URLs)
- **Automatic Background Analysis**: Intent detection runs automatically after response (check server logs)
- **Fast Capture**: No waiting for analysis to complete (~1-2 seconds)

### Analyze a Thought
```bash
curl -X POST "http://localhost:8000/api/v1/thoughts/{thought_id}/analyze"
```

### Get Tasks
```bash
curl "http://localhost:8000/api/v1/analyses/intent/TASK"
```

## AI Processing Costs

Trunq uses OpenAI GPT-3.5-turbo for both extraction and analysis:

**Per Thought:**
- Extraction: ~$0.002 (entities: people, projects, dates, actions, URLs)
- Analysis: ~$0.002 (intent detection: TASK/IDEA/NOTE/QUESTION + structured data)
- **Total: ~$0.004 per thought**

**Volume Estimates:**
- 100 thoughts = $0.40
- 1,000 thoughts = $4.00
- 10,000 thoughts = $40.00

**Features:**
- Automatic fallback to keyword matching if API key is not set
- Graceful degradation - system works without OpenAI
- Background processing prevents blocking user experience

## Next Steps

- Add authentication and authorization
- Add tests with pytest
- Implement connection graph building
- Add more sophisticated filtering and search
- Add batch analysis endpoints
- Consider upgrading to GPT-4 for even better accuracy
