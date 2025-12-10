from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from sqlalchemy import Column, DateTime, Enum as SqlEnum, Integer, String, Text

from .database import Base


class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, default="", nullable=False)
    status = Column(SqlEnum(TaskStatus), default=TaskStatus.TODO, nullable=False)
    priority = Column(SqlEnum(TaskPriority), default=TaskPriority.MEDIUM, nullable=False)
    due_date = Column(DateTime, nullable=True)
    tags = Column(String(255), default="", nullable=False)
    created_at = Column(DateTime, default=_utc_now, nullable=False)
    updated_at = Column(DateTime, default=_utc_now, onupdate=_utc_now, nullable=False)

    def tag_list(self) -> list[str]:
        raw = self.tags or ""
        return [tag.strip() for tag in raw.split(",") if tag.strip()]

    def set_tags(self, tags: Optional[list[str]]):
        if tags is None:
            self.tags = ""
            return
        self.tags = ",".join(sorted({tag.strip() for tag in tags if tag.strip()}))
