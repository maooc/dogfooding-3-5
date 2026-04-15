"""
任务管理API服务启动入口。

提供完整的任务管理RESTful API，包括：
- 任务的创建、查询、更新、删除
- 任务状态流转（待办/进行中/已完成）
- 任务优先级管理（低/中/高）
- 分页查询、状态筛选、关键字搜索

启动命令: uvicorn main:app --reload
API文档: http://localhost:8000/docs
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from core.config import settings, engine, Base
from api.v1 import tasks as tasks_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理。
    
    Args:
        app: FastAPI应用实例。
        
    Yields:
        None
    """
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="团队任务追踪管理后端API服务",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """全局异常处理器。
    
    Args:
        request: 请求对象。
        exc: 异常对象。
        
    Returns:
        JSONResponse: 统一格式的错误响应。
    """
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "服务器内部错误",
            "detail": str(exc)
        }
    )


@app.get("/", tags=["health"])
def root() -> dict:
    """根路径健康检查端点。
    
    Returns:
        dict: 服务状态信息。
    """
    return {
        "success": True,
        "message": "任务管理API服务运行正常",
        "version": settings.VERSION,
        "docs_url": "/docs"
    }


@app.get("/health", tags=["health"])
def health_check() -> dict:
    """健康检查端点。
    
    Returns:
        dict: 健康状态信息。
    """
    return {
        "success": True,
        "status": "healthy"
    }


app.include_router(tasks_router.router, prefix="/api/v1")
