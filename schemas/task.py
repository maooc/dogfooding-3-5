"""
任务数据验证和序列化模块，定义Pydantic模型。
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from models.task import TaskStatus, TaskPriority


class TaskBase(BaseModel):
    """任务基础模型，包含共享字段。
    
    Attributes:
        title: 任务标题，必填，1-200字符。
        description: 任务描述，可选，最大1000字符。
        status: 任务状态，默认待办。
        priority: 任务优先级，默认中优先级。
        deadline: 截止时间，可选。
    """
    title: str = Field(..., min_length=1, max_length=200, description="任务标题")
    description: Optional[str] = Field(None, max_length=1000, description="任务描述")
    status: TaskStatus = Field(default=TaskStatus.TODO, description="任务状态")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="任务优先级")
    deadline: Optional[datetime] = Field(None, description="截止时间")


class TaskCreate(TaskBase):
    """任务创建模型，用于创建请求验证。"""
    pass


class TaskUpdate(BaseModel):
    """任务更新模型，所有字段可选，用于部分更新。
    
    Attributes:
        title: 任务标题，可选。
        description: 任务描述，可选。
        status: 任务状态，可选。
        priority: 任务优先级，可选。
        deadline: 截止时间，可选。
    """
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="任务标题")
    description: Optional[str] = Field(None, max_length=1000, description="任务描述")
    status: Optional[TaskStatus] = Field(None, description="任务状态")
    priority: Optional[TaskPriority] = Field(None, description="任务优先级")
    deadline: Optional[datetime] = Field(None, description="截止时间")


class TaskResponse(TaskBase):
    """任务响应模型，包含完整任务数据。
    
    Attributes:
        id: 任务ID。
        created_at: 创建时间。
    """
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="任务ID")
    created_at: datetime = Field(..., description="创建时间")


class TaskListResponse(BaseModel):
    """任务列表响应模型，支持分页。
    
    Attributes:
        items: 任务列表。
        total: 总记录数。
        page: 当前页码。
        page_size: 每页数量。
        total_pages: 总页数。
    """
    items: list[TaskResponse] = Field(..., description="任务列表")
    total: int = Field(..., description="总记录数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    total_pages: int = Field(..., description="总页数")


class TaskFilter(BaseModel):
    """任务筛选模型，用于查询参数验证。
    
    Attributes:
        status: 状态筛选，可选。
        priority: 优先级筛选，可选。
        keyword: 关键字搜索，可选。
        page: 页码，默认1。
        page_size: 每页数量，默认10，最大100。
    """
    status: Optional[TaskStatus] = Field(None, description="状态筛选")
    priority: Optional[TaskPriority] = Field(None, description="优先级筛选")
    keyword: Optional[str] = Field(None, description="关键字搜索")
    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=10, ge=1, le=100, description="每页数量")
