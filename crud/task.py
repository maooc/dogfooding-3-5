from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional, List, Tuple
from models.task import Task, TaskStatus, TaskPriority
from schemas.task import TaskCreate, TaskUpdate
import math


def create_task(db: Session, task: TaskCreate) -> Task:
    """
    Create a new task in the database.
    
    Args:
        db: Database session
        task: Task creation schema with required fields
        
    Returns:
        Task: The newly created task instance
        
    Example:
        task_data = TaskCreate(title="New Task", description="Task description")
        new_task = create_task(db, task_data)
    """
    db_task = Task(
        title=task.title,
        description=task.description,
        status=TaskStatus.TODO,
        priority=TaskPriority(task.priority.value),
        due_date=task.due_date
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def get_task(db: Session, task_id: int) -> Optional[Task]:
    """
    Retrieve a single task by its ID.
    
    Args:
        db: Database session
        task_id: Unique identifier of the task
        
    Returns:
        Optional[Task]: The task if found, None otherwise
        
    Example:
        task = get_task(db, 1)
        if task:
            print(task.title)
    """
    return db.query(Task).filter(Task.id == task_id).first()


def get_tasks(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    keyword: Optional[str] = None
) -> Tuple[List[Task], int]:
    """
    Retrieve a paginated list of tasks with optional filtering.
    
    Args:
        db: Database session
        page: Page number (1-indexed)
        page_size: Number of items per page
        status: Optional status filter
        priority: Optional priority filter
        keyword: Optional keyword search in title and description
        
    Returns:
        Tuple[List[Task], int]: A tuple containing the list of tasks and total count
        
    Example:
        tasks, total = get_tasks(db, page=1, page_size=10, status=TaskStatus.TODO)
    """
    query = db.query(Task)
    
    if status:
        query = query.filter(Task.status == status)
    
    if priority:
        query = query.filter(Task.priority == priority)
    
    if keyword:
        search_pattern = f"%{keyword}%"
        query = query.filter(
            or_(
                Task.title.ilike(search_pattern),
                Task.description.ilike(search_pattern)
            )
        )
    
    total = query.count()
    
    offset = (page - 1) * page_size
    tasks = query.order_by(Task.created_at.desc()).offset(offset).limit(page_size).all()
    
    return tasks, total


def update_task(db: Session, task_id: int, task_update: TaskUpdate) -> Optional[Task]:
    """
    Update an existing task with new data.
    
    Supports partial updates - only provided fields will be updated.
    
    Args:
        db: Database session
        task_id: Unique identifier of the task to update
        task_update: Schema containing fields to update
        
    Returns:
        Optional[Task]: The updated task if found, None otherwise
        
    Example:
        update_data = TaskUpdate(status=TaskStatus.COMPLETED)
        updated_task = update_task(db, 1, update_data)
    """
    db_task = db.query(Task).filter(Task.id == task_id).first()
    
    if not db_task:
        return None
    
    update_data = task_update.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        if field == "status" and value:
            setattr(db_task, field, TaskStatus(value.value))
        elif field == "priority" and value:
            setattr(db_task, field, TaskPriority(value.value))
        else:
            setattr(db_task, field, value)
    
    db.commit()
    db.refresh(db_task)
    return db_task


def delete_task(db: Session, task_id: int) -> bool:
    """
    Delete a task from the database.
    
    Args:
        db: Database session
        task_id: Unique identifier of the task to delete
        
    Returns:
        bool: True if task was deleted, False if task was not found
        
    Example:
        success = delete_task(db, 1)
        if success:
            print("Task deleted successfully")
    """
    db_task = db.query(Task).filter(Task.id == task_id).first()
    
    if not db_task:
        return False
    
    db.delete(db_task)
    db.commit()
    return True
