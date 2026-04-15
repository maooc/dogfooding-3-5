from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum
from sqlalchemy.sql import func
from core.database import Base
import enum


class TaskStatus(str, enum.Enum):
    """
    Task status enumeration.
    
    Attributes:
        TODO: Task is pending
        IN_PROGRESS: Task is currently being worked on
        COMPLETED: Task has been completed
    """
    TODO = "待办"
    IN_PROGRESS = "进行中"
    COMPLETED = "已完成"


class TaskPriority(str, enum.Enum):
    """
    Task priority enumeration.
    
    Attributes:
        LOW: Low priority task
        MEDIUM: Medium priority task
        HIGH: High priority task
    """
    LOW = "低"
    MEDIUM = "中"
    HIGH = "高"


class Task(Base):
    """
    Task database model.
    
    Attributes:
        id: Primary key
        title: Task title
        description: Task description
        status: Current status of the task
        priority: Priority level of the task
        created_at: Timestamp when task was created
        due_date: Optional deadline for the task
    """
    
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False, index=True)
    description = Column(String(1000), nullable=True)
    status = Column(
        SQLEnum(TaskStatus),
        default=TaskStatus.TODO,
        nullable=False,
        index=True
    )
    priority = Column(
        SQLEnum(TaskPriority),
        default=TaskPriority.MEDIUM,
        nullable=False,
        index=True
    )
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    due_date = Column(DateTime, nullable=True)
    
    def __repr__(self) -> str:
        return f"<Task(id={self.id}, title='{self.title}', status='{self.status}')>"
