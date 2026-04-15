"""
任务数据模型模块，定义任务表结构。
"""

from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import Column, Integer, String, DateTime, Enum
from core.config import Base


class TaskStatus(str, PyEnum):
    """任务状态枚举类。
    
    Attributes:
        TODO: 待办状态。
        IN_PROGRESS: 进行中状态。
        DONE: 已完成状态。
    """
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TaskPriority(str, PyEnum):
    """任务优先级枚举类。
    
    Attributes:
        LOW: 低优先级。
        MEDIUM: 中优先级。
        HIGH: 高优先级。
    """
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Task(Base):
    """任务数据模型类，映射到数据库任务表。
    
    Attributes:
        id: 主键ID，自增整数。
        title: 任务标题，必填，最大长度200字符。
        description: 任务描述，可选，最大长度1000字符。
        status: 任务状态，默认待办。
        priority: 任务优先级，默认中优先级。
        created_at: 创建时间，自动设置。
        deadline: 截止时间，可选。
    """
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(String(1000), nullable=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.TODO, nullable=False)
    priority = Column(Enum(TaskPriority), default=TaskPriority.MEDIUM, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    deadline = Column(DateTime, nullable=True)
