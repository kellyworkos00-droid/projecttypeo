# Kelly OS

Kelly OS is a lightweight task management system with a FastAPI backend, SQLite persistence, and a zero-build HTML/JS frontend.

## Features
- CRUD tasks with status, priority, due date, tags, and descriptions
- Filters and search from the UI; inline status/priority changes
- Seed data on first start for quick exploration
- REST API documented at `/docs` (OpenAPI served from `/api/openapi.json`)

## Quickstart (backend + UI)
1. Create a virtual environment (optional but recommended):
   ```powershell
   python -m venv .venv; .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Launch the app:
   ```powershell
   uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
   ```
4. Open the UI at http://localhost:8000/ui. API routes live under `/api`.

## Deployment to Vercel

Kelly OS is configured for deployment on Vercel with serverless functions.

### Prerequisites
- Vercel account (https://vercel.com)
- GitHub repository connected to Vercel

### Deploy
1. Push your code to GitHub
2. Import the repository in Vercel dashboard
3. Vercel will auto-detect FastAPI and deploy with:
   - Backend API as serverless functions via `api/index.py`
   - Frontend static files from `frontend/` directory
4. Your app will be live at `your-project.vercel.app`

**Note**: SQLite database will reset on each deployment. For persistent storage, configure a database service (PostgreSQL, MongoDB, etc.) and update the connection string in `backend/database.py`.

## API Notes
- List tasks: `GET /api/tasks?status_filter=&priority_filter=&search=`
- Create task: `POST /api/tasks`
- Update task: `PUT /api/tasks/{id}`
- Update only status: `PATCH /api/tasks/{id}/status`
- Delete task: `DELETE /api/tasks/{id}`

## Tests
Run backend tests with pytest:
```powershell
pytest
```

## Project Structure
- `backend/` — FastAPI app, models, schemas, CRUD
- `api/` — Vercel serverless entrypoint (`api/index.py`)
- `frontend/` — static UI assets served from `/ui`
- `tests/` — pytest suite for task flows
- `vercel.json` — Vercel deployment configuration
- `pyproject.toml` — Python project metadata
