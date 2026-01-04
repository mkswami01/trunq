# Trunq Backend

A FastAPI-based thought capture and analysis system with a clean layered architecture.

## Features

- **Thought Capture**: Capture thoughts from multiple sources (keyboard, mobile, device)
- **Thought Analysis**: Automatic intent detection (TASK, IDEA, NOTE, QUESTION)
- **Layered Architecture**: API → Service → Repository → Database
- **SQLite Storage**: Local database with SQLAlchemy ORM
- **RESTful API**: Full CRUD operations with pagination
- **Auto Documentation**: Swagger UI and ReDoc
- **CORS Enabled**: Ready for frontend integration

## Requirements

- Python 3.8+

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

## Running the Application

Start the development server:
```bash
uvicorn main:app --reload
```

Or run directly:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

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
.
├── main.py              # API layer - FastAPI routes and endpoints
├── api_models.py        # Pydantic models for API requests/responses
├── service.py           # Service layer - Business logic
├── repository.py        # Repository layer - Data access operations
├── db_models.py         # SQLAlchemy database models
├── database.py          # Database connection and session management
├── requirements.txt     # Python dependencies
├── .gitignore          # Git ignore rules
├── README.md           # This file
└── trunq.db            # SQLite database (auto-created)
```

## Architecture

The project follows a clean **4-layer architecture**:

1. **API Layer** (`main.py`) - HTTP endpoints, request/response handling
2. **Service Layer** (`service.py`) - Business logic, orchestration
3. **Repository Layer** (`repository.py`) - Database queries, data access
4. **Storage Layer** (`database.py`, `db_models.py`) - Database schema and connections

## Example Usage

### Capture a Thought
```bash
curl -X POST "http://localhost:8000/api/v1/capture" \
  -H "Content-Type: application/json" \
  -d '{"content": "Need to finish the project by Friday", "source": "keyboard"}'
```

### Analyze a Thought
```bash
curl -X POST "http://localhost:8000/api/v1/thoughts/{thought_id}/analyze"
```

### Get Tasks
```bash
curl "http://localhost:8000/api/v1/analyses/intent/TASK"
```

## Next Steps

- Replace placeholder analysis logic with AI/ML model
- Add authentication and authorization
- Implement environment variables with python-dotenv
- Add tests with pytest
- Add more sophisticated filtering and search
- Add batch analysis endpoints
