# Community Issue Reporter API
It is a backend REST API for recording and tracking community issues such as potholes, broken streetlights, water interruptions, sanitation concerns, electrical faults and safety issues. This is an API-only project: no frontend, authentication, maps, photo upload or cloud deployment.

- **Technology:** Python, Flask, SQLite
- **API development and testing client:** Postman

## Prerequisites
- Python 3.9 or higher
- pip
- Postman (for testing endpoints)

## Requirements
This project depends on the following Python packages (listed in `requirements.txt`):

```
Flask>=2.3.0
```

> SQLite is used via Python's built-in `sqlite3` module, so no separate database driver is required.

## Setup

1. Clone the repository

```bash
git clone https://github.com/Leonitaohenewaa/bsc-final-project-community-issue-reporter.git
cd bsc-final-project-community-issue-reporter
```

2. Create and activate a virtual environment

```bash
python -m venv venv
```

Activate it:

- **Windows:**
  ```bash
  venv\Scripts\activate
  ```
- **macOS/Linux:**
  ```bash
  source venv/bin/activate
  ```

3. Install dependencies

```bash
pip install -r requirements.txt
```

4. Run the App

The database initializes automatically on startup, so either of these works:

**Option 1 - Python directly**
```bash
python app.py
```

**Option 2 - Flask**
```bash
flask --app app run
```
The API will be available at `http://127.0.0.1:5000`.

## Database
The database contains a single `issues` table:

| Field | Description |
|---|---|
| `id` | Automatically generated integer primary key |
| `title` | Required text, 3 to 100 characters |
| `description` | Required text, 10 to 1,000 characters |
| `category` | Required value from `roads`, `sanitation`, `water`, `electricity`, `safety`, or `other` |
| `location` | Required human-readable location, 3 to 150 characters |
| `status` | `reported`, `in_progress`, or `resolved`. Default: `reported` |
| `priority` | `low`, `medium`, or `high`. Default: `medium` |
| `created_at` | Generated when the issue is created |
| `updated_at` | Refreshed whenever the issue is updated |

## API Endpoints
Base URL (local development): `http://127.0.0.1:5000`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Confirms that the server is running. Returns 200. |
| POST | `/issues` | Creates an issue. Requires `title`, `description`, `category`, and `location`. Returns the saved issue and 201. |
| GET | `/issues` | Returns all issues. Supports optional `category`, `status`, and `priority` filters. Returns 200 and a JSON array. |
| GET | `/issues/<id>` | Returns one issue. Returns 200 when found and 404 when the ID does not exist. |
| PATCH | `/issues/<id>` | Updates only the fields included in the JSON body. The body cannot be empty. Returns the updated issue and 200. |
| DELETE | `/issues/<id>` | Deletes one issue. Returns 200 with a confirmation message. A later GET for the same ID must return 404. |

### Filtering examples

```
GET /issues?category=roads
GET /issues?status=reported&priority=high
GET /issues?category=water&status=in_progress&priority=medium
```

The `GET /issues` route builds the `WHERE` clause only from the supported filters and passes filter values as SQL parameters. Unsupported filter values return 400.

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
- `200` - successful read, update, filter, or delete
- `201` - issue created successfully
- `400` - invalid JSON, missing field, invalid value, unsupported filter, or empty update
- `404` - issue ID does not exist
- `500` - unexpected error (returned with a safe message, no stack trace)

## Testing with Postman

### Importing the collection
A ready-made Postman collection and environment are included in the `postman/` folder of this repository:

- `postman/Community Issue Reporter.postman_collection.json`
- `postman/Local.postman_environment.json`

To import them:

1. Open Postman and click **Import** (top left).
2. Select **Upload Files**, then choose `Community Issue Reporter.postman_collection.json` from the `postman/` folder.
3. Repeat the import for `Local.postman_environment.json`.
4. In the top-right environment dropdown, select **Local** so requests use the correct `base_url` (`http://127.0.0.1:5000`).
5. Make sure the Flask app is running locally

### Collection structure
The collection is organized into folders that mirror the API surface:

- **Health** - server status check
- **Create Issues** - valid creation requests, plus missing-field and invalid-value cases
- **Read Issues** - get all issues, get by ID, and get a non-existent ID (404 case)
- **Update Issues** - partial updates via PATCH, plus an empty-body case (400)
- **Delete Issues** - delete a valid issue, then re-fetch it to confirm 404
- **Filters** - single and combined filters (`category`, `status`, `priority`), plus an unsupported filter value (400)
- **Validation Errors** - a consolidated set of 400-response cases across endpoints

### How to test

For each endpoint, run both the success case and at least one validation-error case from the matching folder:
1. Send the request from the relevant folder.
2. Check the response status code against the [Status codes](#status-codes) table.
3. Check the response body matches the expected shape (see the example responses above).
4. For **Update** and **Delete**, follow up with a **GET** on the same ID to confirm the change persisted.

## Demo
A walkthrough of the API, using the saved Postman requests:

1. **Health check** - run `GET /health` to confirm the server is up.
2. **Create an issue** - run `POST /issues` with a valid body; show the 201 response and the generated `id`.
3. **Validation error on create** - run `POST /issues` with a missing field or invalid `category`; show the 400 response.
4. **Read issues** - run `GET /issues` to show the new issue in the list, then `GET /issues/<id>` for that specific issue.
5. **Filtering** - run one or two saved requests from the Filters folder (e.g. `GET /issues?category=roads&status=reported`).
6. **Update an issue** - run `PATCH /issues/<id>` to change `status` or `priority`; show the updated `updated_at`. Then run the empty-body case to show the 400 response.
7. **Delete an issue** - run `DELETE /issues/<id>`, show the confirmation message, then run `GET /issues/<id>` again to show the 404.

## Project Structure

```
community-issue-reporter/
├── app.py                      
├── db.py                       
├── validators.py               
├── schema.sql                  
├── requirements.txt            
├── README.md                   
├── .gitignore
└── postman/
    ├── Community Issue Reporter.postman_collection.json
    └── Local.postman_environment.json
```