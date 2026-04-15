"""
任务CRUD操作模块，封装数据库访问逻辑。
"""

from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from models.task import Task, TaskStatus, TaskPriority
from schemas.task import TaskCreate, TaskUpdate, TaskFilter


def create_task(db: Session, task_data: TaskCreate) -> Task:
    """创建新任务。
    
    Args:
        db: 数据库会话。
        task_data: 任务创建数据。
        
    Returns:
        Task: 创建的任务对象。
    """
    db_task = Task(**task_data.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def get_task_by_id(db: Session, task_id: int) -> Optional[Task]:
    """根据ID获取任务。
    
    Args:
        db: 数据库会话。
        task_id: 任务ID。
        
    Returns:
        Optional[Task]: 任务对象，不存在则返回None。
    """
    return db.query(Task).filter(Task.id == task_id).first()


def get_tasks(db: Session, filters: TaskFilter) -> tuple[list[Task], int]:
    """获取任务列表，支持筛选和分页。
    
    Args:
        db: 数据库会话。
        filters: 筛选和分页参数。
        
    Returns:
        tuple[list[Task], int]: 任务列表和总记录数。
    """
    query = db.query(Task)
    
    if filters.status:
        query = query.filter(Task.status == filters.status)
    
    if filters.priority:
        query = query.filter(Task.priority == filters.priority)
    
    if filters.keyword:
        keyword = f"%{filters.keyword}%"
        query = query.filter(
            (Task.title.ilike(keyword)) | (Task.description.ilike(keyword))
        )
    
    total = query.count()
    
    offset = (filters.page - 1) * filters.page_size
    tasks = query.order_by(Task.created_at.desc()).offset(offset).limit(filters.page_size).all()
    
    return tasks, total


def update_task(db: Session, task: Task, task_data: TaskUpdate) -> Task:
    """更新任务信息。
    
    Args:
        db: 数据库会话。
        task: 现有任务对象。
        task_data: 更新数据。
        
    Returns:
        Task: 更新后的任务对象。
    """
    update_data = task_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(task, field, value)
    
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    """删除任务。
    
    Args:
        db: 数据库会话。
        task: 要删除的任务对象。
    """
    db.delete(task)
    db.commit()


def get_task_statistics(db: Session) -> dict:
    """获取任务统计信息。
    
    Args:
        db: 数据库会话。
        
    Returns:
        dict: 包含各状态任务数量的字典。
    """
    stats = db.query(Task.status, func.count(Task.id)).group_by(Task.status).all()
    return {status.value: count for status, count in stats}
