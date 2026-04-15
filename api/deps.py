"""
API依赖模块，提供路由处理函数依赖注入。
"""

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from core.database import get_db
from crud.task import get_task_by_id
from models.task import Task


def get_task_or_404(task_id: int, db: Session = Depends(get_db)) -> Task:
    """获取任务或返回404错误。
    
    Args:
        task_id: 任务ID。
        db: 数据库会话。
        
    Returns:
        Task: 任务对象。
        
    Raises:
        HTTPException: 任务不存在时返回404错误。
    """
    task = get_task_by_id(db, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"任务ID {task_id} 不存在"
        )
    return task
