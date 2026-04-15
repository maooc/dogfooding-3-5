from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List
from enum import Enum


class TaskStatus(str, Enum):
    """
    Task status enumeration for schema.
    
    Attributes:
        TODO: Task is pending
        IN_PROGRESS: Task is currently being worked on
        COMPLETED: Task has been completed
    """
    TODO = "待办"
    IN_PROGRESS = "进行中"
    COMPLETED = "已完成"


class TaskPriority(str, Enum):
    """
    Task priority enumeration for schema.
    
    Attributes:
        LOW: Low priority task
        MEDIUM: Medium priority task
        HIGH: High priority task
    """
    LOW = "低"
    MEDIUM = "中"
    HIGH = "高"


class TaskBase(BaseModel):
    """
    Base schema for task data.
    
    Attributes:
        title: Task title (1-200 characters)
        description: Optional task description (max 1000 characters)
        priority: Task priority level
        due_date: Optional deadline for the task
    """
    
    title: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Task title",
        examples=["完成项目报告"]
    )
    description: Optional[str] = Field(
        None,
        max_length=1000,
        description="Task description",
        examples=["需要在周五前完成季度项目报告"]
    )
    priority: TaskPriority = Field(
        default=TaskPriority.MEDIUM,
        description="Task priority level"
    )
    due_date: Optional[datetime] = Field(
        None,
        description="Task deadline"
    )


class TaskCreate(TaskBase):
    """
    Schema for creating a new task.
    
    Inherits all fields from TaskBase.
    Status defaults to TODO on creation.
    """
    
    pass


class TaskUpdate(BaseModel):
    """
    Schema for updating an existing task.
    
    All fields are optional to support partial updates.
    
    Attributes:
        title: Updated task title
        description: Updated task description
        status: Updated task status
        priority: Updated task priority
        due_date: Updated task deadline
    """
    
    title: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200,
        description="Updated task title"
    )
    description: Optional[str] = Field(
        None,
        max_length=1000,
        description="Updated task description"
    )
    status: Optional[TaskStatus] = Field(
        None,
        description="Updated task status"
    )
    priority: Optional[TaskPriority] = Field(
        None,
        description="Updated task priority"
    )
    due_date: Optional[datetime] = Field(
        None,
        description="Updated task deadline"
    )


class TaskResponse(TaskBase):
    """
    Schema for task response data.
    
    Includes all task fields plus system-generated fields.
    
    Attributes:
        id: Unique task identifier
        status: Current task status
        created_at: Timestamp when task was created
    """
    
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="Unique task identifier")
    status: TaskStatus = Field(
        default=TaskStatus.TODO,
        description="Current task status"
    )
    created_at: datetime = Field(..., description="Task creation timestamp")


class TaskListResponse(BaseModel):
    """
    Schema for paginated task list response.
    
    Attributes:
        items: List of tasks
        total: Total number of tasks matching the query
        page: Current page number
        page_size: Number of items per page
        total_pages: Total number of pages
    """
    
    items: List[TaskResponse] = Field(..., description="List of tasks")
    total: int = Field(..., description="Total number of tasks")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")
    total_pages: int = Field(..., description="Total number of pages")
