from contextlib import asynccontextmanager
from pathlib import Path
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import Base, SessionLocal, engine, get_db


def _seed_data() -> None:
    db = SessionLocal()
    try:
        if db.query(models.Task).count() == 0:
            sample = [
                schemas.TaskCreate(
                    title="Plan Kelly OS roadmap",
                    description="Outline MVP features and timelines.",
                    priority=models.TaskPriority.HIGH,
                    status=models.TaskStatus.IN_PROGRESS,
                    tags=["planning", "roadmap"],
                ),
                schemas.TaskCreate(
                    title="Design task schema",
                    description="Decide on fields for tasks and storage format.",
                    priority=models.TaskPriority.MEDIUM,
                    status=models.TaskStatus.TODO,
                    tags=["backend"],
                ),
                schemas.TaskCreate(
                    title="Create UI wireframe",
                    description="Sketch main task board layout.",
                    priority=models.TaskPriority.LOW,
                    status=models.TaskStatus.TODO,
                    tags=["frontend"],
                ),
            ]
            for item in sample:
                crud.create_task(db, item)
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    _seed_data()
    yield


app = FastAPI(
    title="Kelly OS",
    version="0.1.0",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/ui", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")


@app.get("/", include_in_schema=False)
def redirect_to_ui():
    return RedirectResponse(url="/ui")


Base.metadata.create_all(bind=engine)


def _serialize(task: models.Task) -> schemas.TaskRead:
    task_dict = {
        'id': task.id,
        'title': task.title,
        'description': task.description,
        'status': task.status,
        'priority': task.priority,
        'due_date': task.due_date,
        'tags': task.tag_list(),
        'created_at': task.created_at,
        'updated_at': task.updated_at,
    }
    return schemas.TaskRead(**task_dict)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/tasks", response_model=List[schemas.TaskRead])
def list_tasks(
    status_filter: Optional[models.TaskStatus] = None,
    priority_filter: Optional[models.TaskPriority] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    tasks = crud.list_tasks(db, status=status_filter, priority=priority_filter, search=search)
    return [_serialize(task) for task in tasks]


@app.get("/api/tasks/{task_id}", response_model=schemas.TaskRead)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return _serialize(task)


@app.post("/api/tasks", response_model=schemas.TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(task_in: schemas.TaskCreate, db: Session = Depends(get_db)):
    task = crud.create_task(db, task_in)
    return _serialize(task)


@app.put("/api/tasks/{task_id}", response_model=schemas.TaskRead)
def update_task(task_id: int, task_in: schemas.TaskUpdate, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    updated = crud.update_task(db, task, task_in)
    return _serialize(updated)


@app.patch("/api/tasks/{task_id}/status", response_model=schemas.TaskRead)
def update_status(task_id: int, status_in: schemas.TaskUpdate, db: Session = Depends(get_db)):
    if status_in.status is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Status is required")
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    updated = crud.update_task(db, task, schemas.TaskUpdate(status=status_in.status))
    return _serialize(updated)


@app.delete("/api/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    crud.delete_task(db, task)
    return None
