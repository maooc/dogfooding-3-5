from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import or_

from models.task import Task, TaskStatus, TaskPriority
from schemas.task import TaskCreate, TaskUpdate


def get_task(db: Session, task_id: int) -> Optional[Task]:
    """
    根据ID获取任务

    Args:
        db: 数据库会话
        task_id: 任务ID

    Returns:
        Optional[Task]: 任务对象，如果不存在则返回None
    """
    return db.query(Task).filter(Task.id == task_id).first()


def get_tasks(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    keyword: Optional[str] = None,
) -> Tuple[List[Task], int]:
    """
    获取任务列表，支持分页、状态筛选、优先级筛选和关键字搜索

    Args:
        db: 数据库会话
        skip: 跳过的记录数
        limit: 每页记录数
        status: 任务状态筛选
        priority: 任务优先级筛选
        keyword: 关键字搜索（标题或描述）

    Returns:
        Tuple[List[Task], int]: (任务列表, 总记录数)
    """
    query = db.query(Task)

    if status:
        query = query.filter(Task.status == status)

    if priority:
        query = query.filter(Task.priority == priority)

    if keyword:
        query = query.filter(
            or_(
                Task.title.contains(keyword),
                Task.description.contains(keyword)
            )
        )

    total = query.count()
    tasks = query.order_by(Task.created_at.desc()).offset(skip).limit(limit).all()

    return tasks, total


def create_task(db: Session, task_in: TaskCreate) -> Task:
    """
    创建新任务

    Args:
        db: 数据库会话
        task_in: 任务创建数据

    Returns:
        Task: 创建的任务对象
    """
    db_task = Task(
        title=task_in.title,
        description=task_in.description,
        status=task_in.status,
        priority=task_in.priority,
        due_date=task_in.due_date,
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def update_task(db: Session, db_task: Task, task_in: TaskUpdate) -> Task:
    """
    更新任务

    Args:
        db: 数据库会话
        db_task: 数据库中的任务对象
        task_in: 任务更新数据

    Returns:
        Task: 更新后的任务对象
    """
    update_data = task_in.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_task, field, value)

    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def delete_task(db: Session, task_id: int) -> bool:
    """
    删除任务

    Args:
        db: 数据库会话
        task_id: 任务ID

    Returns:
        bool: 删除成功返回True，任务不存在返回False
    """
    db_task = get_task(db, task_id)
    if not db_task:
        return False

    db.delete(db_task)
    db.commit()
    return True
