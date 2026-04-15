import enum
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum
from datetime import datetime

from core.database import Base


class TaskStatus(str, enum.Enum):
    TODO = "待办"
    IN_PROGRESS = "进行中"
    COMPLETED = "已完成"


class TaskPriority(str, enum.Enum):
    LOW = "低"
    MEDIUM = "中"
    HIGH = "高"


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.TODO, nullable=False)
    priority = Column(Enum(TaskPriority), default=TaskPriority.MEDIUM, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    due_date = Column(DateTime, nullable=True)

    def __repr__(self) -> str:
        return f"<Task {self.title}>"
