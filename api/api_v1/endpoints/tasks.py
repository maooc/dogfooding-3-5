from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from math import ceil

from api.deps import DBSessionDep
from crud import task as crud_task
from schemas.task import (
    Task,
    TaskCreate,
    TaskUpdate,
    BaseResponse,
    PaginatedResponse,
)
from models.task import TaskStatus, TaskPriority

router = APIRouter()


@router.get("", response_model=PaginatedResponse[Task])
def read_tasks(
    db: DBSessionDep,
    page: int = Query(default=1, ge=1, description="页码"),
    page_size: int = Query(default=10, ge=1, le=100, description="每页记录数"),
    status: Optional[TaskStatus] = Query(default=None, description="按状态筛选"),
    priority: Optional[TaskPriority] = Query(default=None, description="按优先级筛选"),
    keyword: Optional[str] = Query(default=None, description="关键字搜索"),
):
    """
    获取任务列表，支持分页、状态筛选、优先级筛选和关键字搜索
    """
    skip = (page - 1) * page_size
    tasks, total = crud_task.get_tasks(
        db=db,
        skip=skip,
        limit=page_size,
        status=status,
        priority=priority,
        keyword=keyword,
    )
    total_pages = ceil(total / page_size) if page_size > 0 else 0

    return PaginatedResponse(
        data=tasks,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{task_id}", response_model=BaseResponse[Task])
def read_task(task_id: int, db: DBSessionDep):
    """
    根据ID获取任务详情
    """
    db_task = crud_task.get_task(db=db, task_id=task_id)
    if db_task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    return BaseResponse(data=db_task)


@router.post("", response_model=BaseResponse[Task], status_code=201)
def create_task(task_in: TaskCreate, db: DBSessionDep):
    """
    创建新任务
    """
    db_task = crud_task.create_task(db=db, task_in=task_in)
    return BaseResponse(code=201, message="任务创建成功", data=db_task)


@router.put("/{task_id}", response_model=BaseResponse[Task])
def update_task(task_id: int, task_in: TaskUpdate, db: DBSessionDep):
    """
    更新任务
    """
    db_task = crud_task.get_task(db=db, task_id=task_id)
    if db_task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    updated_task = crud_task.update_task(db=db, db_task=db_task, task_in=task_in)
    return BaseResponse(message="任务更新成功", data=updated_task)


@router.delete("/{task_id}", response_model=BaseResponse)
def delete_task(task_id: int, db: DBSessionDep):
    """
    删除任务
    """
    success = crud_task.delete_task(db=db, task_id=task_id)
    if not success:
        raise HTTPException(status_code=404, detail="任务不存在")
    return BaseResponse(message="任务删除成功")
