from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
import math

from core.database import get_db
from models.task import TaskStatus, TaskPriority
from schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    TaskListResponse
)
from crud.task import (
    create_task,
    get_task,
    get_tasks,
    update_task,
    delete_task
)

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=201,
    summary="Create a new task",
    description="Create a new task with the provided information. Title is required."
)
def create_new_task(
    task: TaskCreate,
    db: Session = Depends(get_db)
) -> TaskResponse:
    """
    Create a new task.
    
    Args:
        task: Task creation data with title, description, priority, and due_date
        db: Database session (injected)
        
    Returns:
        TaskResponse: The created task with assigned ID and timestamps
        
    Raises:
        HTTPException: 400 if validation fails
    """
    db_task = create_task(db, task)
    return TaskResponse.model_validate(db_task)


@router.get(
    "/",
    response_model=TaskListResponse,
    summary="Get paginated list of tasks",
    description="Retrieve a paginated list of tasks with optional filtering by status, priority, and keyword search."
)
def list_tasks(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Number of items per page"),
    status: Optional[TaskStatus] = Query(None, description="Filter by task status"),
    priority: Optional[TaskPriority] = Query(None, description="Filter by task priority"),
    keyword: Optional[str] = Query(None, description="Search keyword in title or description"),
    db: Session = Depends(get_db)
) -> TaskListResponse:
    """
    Get a paginated list of tasks with optional filters.
    
    Args:
        page: Page number (1-indexed)
        page_size: Number of items per page (1-100)
        status: Optional status filter
        priority: Optional priority filter
        keyword: Optional keyword search in title and description
        db: Database session (injected)
        
    Returns:
        TaskListResponse: Paginated list of tasks with metadata
    """
    tasks, total = get_tasks(
        db,
        page=page,
        page_size=page_size,
        status=status,
        priority=priority,
        keyword=keyword
    )
    
    total_pages = math.ceil(total / page_size) if total > 0 else 1
    
    return TaskListResponse(
        items=[TaskResponse.model_validate(task) for task in tasks],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get a single task",
    description="Retrieve a single task by its unique identifier."
)
def read_task(
    task_id: int,
    db: Session = Depends(get_db)
) -> TaskResponse:
    """
    Get a single task by ID.
    
    Args:
        task_id: Unique identifier of the task
        db: Database session (injected)
        
    Returns:
        TaskResponse: The requested task
        
    Raises:
        HTTPException: 404 if task not found
    """
    db_task = get_task(db, task_id)
    if not db_task:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found"
        )
    return TaskResponse.model_validate(db_task)


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update a task",
    description="Update an existing task. All fields are optional - only provided fields will be updated."
)
def update_existing_task(
    task_id: int,
    task_update: TaskUpdate,
    db: Session = Depends(get_db)
) -> TaskResponse:
    """
    Update an existing task.
    
    Args:
        task_id: Unique identifier of the task to update
        task_update: Fields to update (all optional)
        db: Database session (injected)
        
    Returns:
        TaskResponse: The updated task
        
    Raises:
        HTTPException: 404 if task not found
    """
    db_task = update_task(db, task_id, task_update)
    if not db_task:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found"
        )
    return TaskResponse.model_validate(db_task)


@router.patch(
    "/{task_id}/status",
    response_model=TaskResponse,
    summary="Update task status",
    description="Update only the status of a task. Useful for task workflow transitions."
)
def update_task_status(
    task_id: int,
    status: TaskStatus = Query(..., description="New status for the task"),
    db: Session = Depends(get_db)
) -> TaskResponse:
    """
    Update the status of a task.
    
    Args:
        task_id: Unique identifier of the task
        status: New status value
        db: Database session (injected)
        
    Returns:
        TaskResponse: The updated task
        
    Raises:
        HTTPException: 404 if task not found
    """
    task_update = TaskUpdate(status=status)
    db_task = update_task(db, task_id, task_update)
    if not db_task:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found"
        )
    return TaskResponse.model_validate(db_task)


@router.delete(
    "/{task_id}",
    status_code=204,
    summary="Delete a task",
    description="Delete a task by its unique identifier. This action cannot be undone."
)
def delete_existing_task(
    task_id: int,
    db: Session = Depends(get_db)
) -> None:
    """
    Delete a task.
    
    Args:
        task_id: Unique identifier of the task to delete
        db: Database session (injected)
        
    Raises:
        HTTPException: 404 if task not found
    """
    success = delete_task(db, task_id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found"
        )
