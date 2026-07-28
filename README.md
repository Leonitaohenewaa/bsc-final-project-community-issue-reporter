### Community Issue Reporter API
It is a backend REST API for recording and tracking community issues such as potholes, broken streetlights, water interruptions, sanitation concerns, electrical faults and safety issues. This is an API-only project: no frontend, authentication, maps, photo uploads, or cloud deployment.

- Technology: Python, Flask, SQLite 
- API development and testing client: Postman

## Prerequisites
- Python 3.9 or higher
- pip
- Postman (for testing endpoints)

## Setup
- Clone the repository
```bash
git clone https://github.com/Leonitaohenewaa/bsc-final-project-community-issue-reporter.git
cd bsc-final-project-community-issue-reporter
```

- Create and activate a virtual environment
```bash
python -m venv venv
```

- Install dependencies
```bash
pip install -r requirements.txt
```
   
- Run the App
The database initializes automatically on startup, so either of these works:

Option 1 — Python directly
```bash
python app.py
```

Option 2 — Flask
```bash
flask --app app run
```

The API will be available at http://127.0.0.1:5000.

## Database
The database contains a single issues table:

Fields: 
- id: automatically generated integer primary key. 
- title: required text, 3 to 100 characters. 
- description: required text, 10 to 1,000 characters. 
- category: required value from roads, sanitation, water, electricity, safety, or other. 
- location: required human-readable location, 3 to 150 characters. 
- status: reported, in_progress, or resolved. Default: reported. 
- priority: low, medium, or high. Default: medium. 
- created_at: generated when the issue is created. 
- updated_at: refreshed whenever the issue is updated. 

## API Endpoints
Base URL (local development): http://127.0.0.1:5000

Endpoints:
- GET /health — Confirms that the server is running. Returns 200.

- POST /issues — Creates an issue. Requires title, description, category and location. Returns the saved issue and 201.

- GET /issues — Returns all issues. Supports optional category, status, and priority filters. Returns 200 and a JSON array.

- GET /issues/<id> — Returns one issue. Returns 200 when found and 404 when the ID does not exist.

- PATCH /issues/<id> — Updates only the fields included in the JSON body. The body cannot be empty. Returns the updated issue and 200.

- DELETE /issues/<id> — Deletes one issue. Returns 200 with a confirmation message. A later GET for the same ID must return 404.


Filtering examples: 
GET /issues?category=roads
GET /issues?status=reported&priority=high
GET /issues?category=water&status=in_progress&priority=medium

The GET /issues route should build the WHERE clause only from the supported filters and should 
pass filter values as SQL parameters. Unsupported filter values return 400.


## Example create request
```json
{
  "title": "Large pothole near school",
  "description": "A deep pothole is damaging cars near the main entrance.",
  "category": "roads",
  "location": "Oak Street and 3rd Avenue",
  "priority": "high"
}
```
## Example success response
```json
{
  "data": {
    "id": 1,
    "title": "Large pothole near school",
    "status": "reported",
    "priority": "high"
  },
  "message": "Issue created successfully"
}
```

## Example error response
```json
{
  "error": "ValidationError",
  "message": "category must be one of the supported values",
  "field": "category"
}
```
## Status codes
- 200 — successful read, update, filter, or delete
- 201 — issue created successfully
- 400 — invalid JSON, missing field, invalid value, unsupported filter, or empty update
- 404 — issue ID does not exist
- 500 — unexpected error (returned with a safe message, no stack trace)


## Testing with Postman
Import the API endpoints above into Postman (manually, or via an exported collection once available) and test each route including success and validation-error cases.