from datetime import datetime, timezone
from typing import Iterable, List, Optional

from sqlalchemy.orm import Session

from . import models, schemas


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _apply_tags(instance: models.Task, tags: Optional[List[str]]):
    instance.set_tags(tags)


def list_tasks(
    db: Session,
    status: Optional[models.TaskStatus] = None,
    priority: Optional[models.TaskPriority] = None,
    search: Optional[str] = None,
) -> List[models.Task]:
    query = db.query(models.Task)

    if status:
        query = query.filter(models.Task.status == status)
    if priority:
        query = query.filter(models.Task.priority == priority)
    if search:
        pattern = f"%{search.lower()}%"
        query = query.filter(models.Task.title.ilike(pattern))

    return query.order_by(models.Task.due_date.is_(None), models.Task.due_date, models.Task.id).all()


def get_task(db: Session, task_id: int) -> Optional[models.Task]:
    return db.query(models.Task).filter(models.Task.id == task_id).first()


def create_task(db: Session, task_in: schemas.TaskCreate) -> models.Task:
    task = models.Task(
        title=task_in.title,
        description=task_in.description or "",
        status=task_in.status,
        priority=task_in.priority,
        due_date=task_in.due_date,
        created_at=_utc_now(),
        updated_at=_utc_now(),
    )
    _apply_tags(task, task_in.tags)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def update_task(db: Session, task: models.Task, task_in: schemas.TaskUpdate) -> models.Task:
    if task_in.title is not None:
        task.title = task_in.title
    if task_in.description is not None:
        task.description = task_in.description
    if task_in.status is not None:
        task.status = task_in.status
    if task_in.priority is not None:
        task.priority = task_in.priority
    if task_in.due_date is not None:
        task.due_date = task_in.due_date
    if task_in.tags is not None:
        _apply_tags(task, task_in.tags)
    task.updated_at = _utc_now()
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: models.Task) -> None:
    db.delete(task)
    db.commit()
