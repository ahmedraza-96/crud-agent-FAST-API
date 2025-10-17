# AI Agent API

A Python-based AI agent with MongoDB integration for CRUD operations using FastAPI.

## Features

- **FastAPI Framework**: Modern, fast web framework for building APIs
- **MongoDB Integration**: Async MongoDB operations using Motor driver
- **Data Validation**: Pydantic models for request/response validation
- **CRUD Operations**: Complete Create, Read, Update, Delete functionality
- **Error Handling**: Comprehensive error handling with proper HTTP status codes
- **Pagination**: Built-in pagination support for listing records
- **Filtering**: Search and filter records by name and content
- **CORS Support**: Cross-origin resource sharing enabled
- **Health Checks**: Built-in health check endpoints
- **Logging**: Structured logging for monitoring and debugging

## Project Structure

```
app/
├── config/
│   └── database.py          # MongoDB connection configuration
├── models/
│   └── schemas.py           # Pydantic models for validation
├── services/
│   └── crud_service.py      # Business logic for CRUD operations
└── main.py                  # FastAPI application entry point
requirements.txt             # Python dependencies
README.md                   # This file
```

## Prerequisites

- Python 3.8+
- MongoDB (local installation or cloud service like MongoDB Atlas)
- pip (Python package manager)

## Installation

1. **Clone the repository** (if applicable) or navigate to the project directory

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   Create a `.env` file in the root directory with the following variables:
   ```env
   MONGODB_URL=mongodb://localhost:27017
   DATABASE_NAME=ai_agent_db
   ```

   For production or cloud MongoDB (e.g., MongoDB Atlas):
   ```env
   MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net
   DATABASE_NAME=ai_agent_db
   ```

4. **Start MongoDB** (if running locally):
   Make sure MongoDB is running on your system or update the connection URL accordingly.

## Usage

### Running the Application

1. **Development mode**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Production mode**:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

The API will be available at `http://localhost:8000`

### API Documentation

Once the server is running, you can access:
- **Interactive API docs**: http://localhost:8000/docs (Swagger UI)
- **ReDoc documentation**: http://localhost:8000/redoc
- **OpenAPI schema**: http://localhost:8000/openapi.json

## API Endpoints

### Health Check

- `GET /` - Basic health check
- `GET /health` - Detailed health check

### Records CRUD Operations

#### 1. Create Record
```http
POST /add
Content-Type: application/json

{
  "name": "Sample Record",
  "description": "This is a sample record",
  "data": {
    "category": "example",
    "priority": "high"
  }
}
```

**Response**:
```json
{
  "success": true,
  "message": "Record created successfully",
  "data": {
    "record_id": "...",
    "record": {
      "id": "...",
      "name": "Sample Record",
      "description": "This is a sample record",
      "data": {...},
      "created_at": "2023-...",
      "updated_at": "2023-..."
    }
  }
}
```

#### 2. Get Record by ID
```http
GET /records/{record_id}
```

**Response**:
```json
{
  "id": "...",
  "name": "Sample Record",
  "description": "This is a sample record",
  "data": {...},
  "created_at": "2023-...",
  "updated_at": "2023-..."
}
```

#### 3. Get All Records (with pagination and filtering)
```http
GET /records?page=1&per_page=10&name=sample&search=example
```

**Response**:
```json
[
  {
    "id": "...",
    "name": "Sample Record",
    "description": "This is a sample record",
    "data": {...},
    "created_at": "2023-...",
    "updated_at": "2023-..."
  }
]
```

#### 4. Update Record
```http
PUT /update/{record_id}
Content-Type: application/json

{
  "name": "Updated Record Name",
  "description": "Updated description"
}
```

**Response**:
```json
{
  "success": true,
  "message": "Record updated successfully",
  "data": {
    "record_id": "...",
    "record": {...}
  }
}
```

#### 5. Delete Record
```http
DELETE /delete/{record_id}
```

**Response**:
```json
{
  "success": true,
  "message": "Record deleted successfully",
  "data": {
    "record_id": "..."
  }
}
```

#### 6. Get Records Count
```http
GET /records/count?name=sample
```

**Response**:
```json
{
  "total": 42
}
```

## Query Parameters

### Pagination
- `page` (int): Page number (default: 1, minimum: 1)
- `per_page` (int): Number of records per page (default: 10, maximum: 100)

### Filtering
- `name` (str): Filter records by name (partial match, case-insensitive)
- `search` (str): General search term (searches in name and description fields)

## Data Models

### RecordCreate
```python
{
  "name": "str (required, 1-100 chars)",
  "description": "str (optional, max 500 chars)",
  "data": "dict (optional, additional key-value pairs)"
}
```

### RecordUpdate
```python
{
  "name": "str (optional, 1-100 chars)",
  "description": "str (optional, max 500 chars)",
  "data": "dict (optional)"
}
```

## Error Handling

The API returns standardized error responses:

```json
{
  "success": false,
  "message": "Error description",
  "error_code": "ERROR_CODE",
  "details": {
    "error": "Detailed error message"
  }
}
```

### Common HTTP Status Codes

- `200`: Success
- `201`: Created
- `400`: Bad Request (validation errors)
- `404`: Not Found
- `500`: Internal Server Error

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MONGODB_URL` | `mongodb://localhost:27017` | MongoDB connection URL |
| `DATABASE_NAME` | `ai_agent_db` | Database name to use |

### MongoDB Connection Options

**Local MongoDB**:
```env
MONGODB_URL=mongodb://localhost:27017
```

**MongoDB Atlas (Cloud)**:
```env
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net
```

**With authentication options**:
```env
MONGODB_URL=mongodb://username:password@localhost:27017/ai_agent_db?authSource=admin
```

## Development

### Code Structure

- **Modular Design**: Code is organized into separate modules for maintainability
- **Async/Await**: All database operations are asynchronous for better performance
- **Type Hints**: Full type annotation support for better IDE experience
- **Validation**: Input validation using Pydantic models
- **Error Handling**: Comprehensive error handling with proper logging

### Adding New Features

1. **New Models**: Add to `app/models/schemas.py`
2. **Database Operations**: Extend `app/services/crud_service.py`
3. **API Endpoints**: Add to `app/main.py`

### Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest

# Run with coverage
pytest --cov=app
```

## Deployment

### Docker Deployment

Create a `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app/ ./app/

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t ai-agent-api .
docker run -p 8000:8000 -e MONGODB_URL=your_mongodb_url ai-agent-api
```

### Production Deployment

For production deployment, consider:
- Using a production WSGI server (Gunicorn with Uvicorn workers)
- Setting up proper logging configuration
- Using environment-specific configuration files
- Setting up health check endpoints for load balancers
- Implementing rate limiting and authentication if needed

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs` when running the server
- Review the example requests and responses in this README
