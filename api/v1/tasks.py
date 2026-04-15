"""
任务API路由模块，实现任务相关的RESTful端点。
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import Optional
from core.database import get_db
from models.task import Task, TaskStatus, TaskPriority
from schemas.task import (
    TaskCreate, TaskUpdate, TaskResponse, 
    TaskListResponse, TaskFilter
)
from crud.task import create_task, get_tasks, update_task, delete_task
from api.deps import get_task_or_404

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_new_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db)
) -> Task:
    """创建新任务。
    
    Args:
        task_data: 任务创建数据。
        db: 数据库会话。
        
    Returns:
        Task: 创建的任务对象。
    """
    return create_task(db, task_data)


@router.get("", response_model=TaskListResponse)
def list_tasks(
    status: Optional[TaskStatus] = Query(None, description="状态筛选"),
    priority: Optional[TaskPriority] = Query(None, description="优先级筛选"),
    keyword: Optional[str] = Query(None, description="关键字搜索"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db)
) -> dict:
    """获取任务列表，支持筛选和分页。
    
    Args:
        status: 状态筛选参数。
        priority: 优先级筛选参数。
        keyword: 关键字搜索参数。
        page: 页码。
        page_size: 每页数量。
        db: 数据库会话。
        
    Returns:
        dict: 包含任务列表和分页信息的字典。
    """
    filters = TaskFilter(
        status=status,
        priority=priority,
        keyword=keyword,
        page=page,
        page_size=page_size
    )
    
    tasks, total = get_tasks(db, filters)
    total_pages = (total + page_size - 1) // page_size
    
    return {
        "items": tasks,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages
    }


@router.get("/{task_id}", response_model=TaskResponse)
def get_task_detail(
    task: Task = Depends(get_task_or_404)
) -> Task:
    """获取任务详情。
    
    Args:
        task: 任务对象（通过依赖注入获取）。
        
    Returns:
        Task: 任务对象。
    """
    return task


@router.put("/{task_id}", response_model=TaskResponse)
def update_task_info(
    task_data: TaskUpdate,
    task: Task = Depends(get_task_or_404),
    db: Session = Depends(get_db)
) -> Task:
    """更新任务信息。
    
    Args:
        task_data: 任务更新数据。
        task: 现有任务对象。
        db: 数据库会话。
        
    Returns:
        Task: 更新后的任务对象。
    """
    return update_task(db, task, task_data)


@router.patch("/{task_id}", response_model=TaskResponse)
def partial_update_task(
    task_data: TaskUpdate,
    task: Task = Depends(get_task_or_404),
    db: Session = Depends(get_db)
) -> Task:
    """部分更新任务信息。
    
    Args:
        task_data: 任务更新数据。
        task: 现有任务对象。
        db: 数据库会话。
        
    Returns:
        Task: 更新后的任务对象。
    """
    return update_task(db, task, task_data)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task_by_id(
    task: Task = Depends(get_task_or_404),
    db: Session = Depends(get_db)
) -> None:
    """删除任务。
    
    Args:
        task: 要删除的任务对象。
        db: 数据库会话。
    """
    delete_task(db, task)
