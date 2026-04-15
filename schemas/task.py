from datetime import datetime
from typing import Optional, List, Generic, TypeVar
from pydantic import BaseModel, Field, field_validator

from models.task import TaskStatus, TaskPriority


T = TypeVar('T')


class BaseResponse(BaseModel, Generic[T]):
    code: int = Field(default=200, description="响应状态码")
    message: str = Field(default="success", description="响应消息")
    data: Optional[T] = Field(default=None, description="响应数据")


class PaginatedResponse(BaseModel, Generic[T]):
    code: int = Field(default=200, description="响应状态码")
    message: str = Field(default="success", description="响应消息")
    data: List[T] = Field(description="数据列表")
    total: int = Field(description="总记录数")
    page: int = Field(description="当前页码")
    page_size: int = Field(description="每页记录数")
    total_pages: int = Field(description="总页数")


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="任务标题")
    description: Optional[str] = Field(default=None, description="任务描述")
    status: TaskStatus = Field(default=TaskStatus.TODO, description="任务状态")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="任务优先级")
    due_date: Optional[datetime] = Field(default=None, description="截止时间")


class TaskCreate(TaskBase):
    @field_validator('title')
    def title_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("任务标题不能为空")
        return v.strip()


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200, description="任务标题")
    description: Optional[str] = Field(default=None, description="任务描述")
    status: Optional[TaskStatus] = Field(default=None, description="任务状态")
    priority: Optional[TaskPriority] = Field(default=None, description="任务优先级")
    due_date: Optional[datetime] = Field(default=None, description="截止时间")


class Task(TaskBase):
    id: int = Field(description="任务ID")
    created_at: datetime = Field(description="创建时间")

    class Config:
        from_attributes = True
