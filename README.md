# Travel Planner API

A RESTful API application for managing travel projects and places using FastAPI. This application allows travelers to plan trips, collect desired places to visit from the Art Institute of Chicago API, and manage notes and visit status for each place.

## Features

- **Travel Projects Management**: Create, read, update, and delete travel projects
- **Places Management**: Add places from Art Institute of Chicago API to projects, update notes, and mark as visited
- **Validation**: Automatic validation of places against external API
- **Business Logic**: 
  - Maximum 10 places per project
  - Cannot delete projects with visited places
  - Automatic project completion when all places are visited
- **API Documentation**: Interactive Swagger/OpenAPI documentation

## Tech Stack

- **Framework**: FastAPI
- **Database**: SQLite
- **ORM**: SQLAlchemy
- **API Integration**: Art Institute of Chicago API
- **Validation**: Pydantic

## Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Docker and Docker Compose (optional, for containerized deployment)

## Installation

### Option 1: Local Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd TestTaskJopa
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
```

3. Activate the virtual environment:
- On Windows:
```bash
venv\Scripts\activate
```
- On Linux/Mac:
```bash
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Run the application:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### Option 2: Docker Installation

1. Build and run with Docker Compose:
```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, you can access:

- **Interactive API Documentation (Swagger)**: http://localhost:8000/docs
- **Alternative API Documentation (ReDoc)**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## API Endpoints

### Travel Projects

#### Create Project
- **POST** `/api/projects/`
- **Description**: Create a new travel project with optional places
- **Request Body**:
```json
{
  "name": "Summer Trip to Chicago",
  "description": "Exploring art and culture",
  "start_date": "2024-06-01",
  "places": [
    {
      "external_id": "12345",
      "notes": "Must see!",
      "visited": false
    }
  ]
}
```

#### List Projects
- **GET** `/api/projects/`
- **Query Parameters**:
  - `skip` (int, default: 0): Number of records to skip
  - `limit` (int, default: 100): Maximum number of records to return
  - `is_completed` (bool, optional): Filter by completion status

#### Get Project
- **GET** `/api/projects/{project_id}`
- **Description**: Get a single project with all its places

#### Update Project
- **PUT** `/api/projects/{project_id}`
- **Description**: Update project information (name, description, start_date)
- **Request Body** (all fields optional):
```json
{
  "name": "Updated Project Name",
  "description": "Updated description",
  "start_date": "2024-07-01"
}
```

#### Delete Project
- **DELETE** `/api/projects/{project_id}`
- **Description**: Delete a project (only if no places are visited)

### Places

#### Add Place to Project
- **POST** `/api/projects/{project_id}/places/`
- **Description**: Add a place to an existing project
- **Request Body**:
```json
{
  "external_id": "67890",
  "notes": "Beautiful artwork",
  "visited": false
}
```

#### List Places
- **GET** `/api/projects/{project_id}/places/`
- **Query Parameters**:
  - `skip` (int, default: 0): Number of records to skip
  - `limit` (int, default: 100): Maximum number of records to return
  - `visited` (bool, optional): Filter by visited status

#### Get Place
- **GET** `/api/projects/{project_id}/places/{place_id}`
- **Description**: Get a single place within a project

#### Update Place
- **PUT** `/api/projects/{project_id}/places/{place_id}`
- **Description**: Update place notes and/or visited status
- **Request Body** (all fields optional):
```json
{
  "notes": "Updated notes",
  "visited": true
}
```

## Example Requests

### Create a Project with Places

```bash
curl -X POST "http://localhost:8000/api/projects/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Chicago Art Tour",
    "description": "Exploring the Art Institute",
    "start_date": "2024-06-15",
    "places": [
      {
        "external_id": "27992",
        "notes": "Famous painting",
        "visited": false
      },
      {
        "external_id": "28560",
        "notes": "Must see sculpture",
        "visited": false
      }
    ]
  }'
```

### Add a Place to Existing Project

```bash
curl -X POST "http://localhost:8000/api/projects/1/places/" \
  -H "Content-Type: application/json" \
  -d '{
    "external_id": "28560",
    "notes": "Beautiful artwork",
    "visited": false
  }'
```

### Mark a Place as Visited

```bash
curl -X PUT "http://localhost:8000/api/projects/1/places/1" \
  -H "Content-Type: application/json" \
  -d '{
    "visited": true,
    "notes": "Visited on June 20th"
  }'
```

### List All Projects

```bash
curl -X GET "http://localhost:8000/api/projects/?skip=0&limit=10"
```

## Art Institute of Chicago API

This application integrates with the [Art Institute of Chicago API](https://api.artic.edu/docs/#collections) to validate and fetch artwork information. 

**Note**: When adding places, you must use valid artwork IDs from the Art Institute API. You can search for artworks using their API:
- Search endpoint: `GET https://api.artic.edu/api/v1/artworks/search?q={query}`
- Get artwork: `GET https://api.artic.edu/api/v1/artworks/{id}`

Example artwork IDs you can use for testing:
- `27992` - A Sunday on La Grande Jatte
- `28560` - The Bedroom
- `20684` - Nighthawks

## Validation Rules

1. **Project Name**: Required, minimum 1 character, maximum 200 characters
2. **Places per Project**: Minimum 0, maximum 10 places
3. **Place Validation**: All places must exist in Art Institute API before being added
4. **Duplicate Places**: Same external_id cannot be added twice to the same project
5. **Project Deletion**: Projects with visited places cannot be deleted
6. **Project Completion**: Automatically marked as completed when all places are visited

## Database

The application uses SQLite database (`travel_planner.db`) which is automatically created on first run. The database schema includes:

- **projects**: Stores project information
- **places**: Stores places associated with projects

## Postman Collection

A Postman collection is available in the repository (`Travel_Planner_API.postman_collection.json`) with all endpoints and example requests. Import it into Postman to test the API easily.

## Project Structure

```
TestTaskJopa/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── services.py          # External API integration
│   └── routers/
│       ├── __init__.py
│       ├── projects.py      # Project endpoints
│       └── places.py        # Place endpoints
├── requirements.txt         # Python dependencies
├── Dockerfile              # Docker configuration
├── docker-compose.yml      # Docker Compose configuration
├── README.md              # This file
└── Travel_Planner_API.postman_collection.json  # Postman collection
```

## Error Handling

The API returns appropriate HTTP status codes:

- `200 OK`: Successful GET/PUT request
- `201 Created`: Successful POST request
- `204 No Content`: Successful DELETE request
- `400 Bad Request`: Validation error or business rule violation
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Request body validation error

## Testing

You can test the API using:
1. The interactive Swagger documentation at `/docs`
2. Postman collection (import `Travel_Planner_API.postman_collection.json`)
3. curl commands (examples provided above)

## Caching

The application includes basic in-memory caching for Art Institute API responses to reduce external API calls and improve performance.

## Future Enhancements

Potential improvements for production:
- Authentication and authorization
- More sophisticated caching (Redis)
- Database migrations (Alembic)
- Unit and integration tests
- Rate limiting
- Logging and monitoring
- Production database (PostgreSQL)

## License

This project is created for assessment purposes.

## Contact

For questions or issues, please contact the development team.
