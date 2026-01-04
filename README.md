# FastAPI Boilerplate

A basic FastAPI application boilerplate to get you started quickly.

## Features

- FastAPI framework with automatic API documentation
- CORS middleware configured
- Example endpoints
- Health check endpoint
- Environment-based configuration ready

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

- `GET /` - Root endpoint
- `GET /health` - Health check
- `GET /api/v1/items/{item_id}` - Example endpoint with path and query parameters

## Project Structure

```
.
├── main.py              # Main application file
├── requirements.txt     # Python dependencies
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

## Next Steps

- Add database integration (SQLAlchemy, MongoDB, etc.)
- Create API routers for better organization
- Add authentication and authorization
- Implement environment variables with python-dotenv
- Add tests with pytest
